import uuid
import json
import time
import threading

from flask import jsonify, request, current_app, stream_with_context
from http import HTTPStatus

from flask.wrappers import Response

from services import WorkflowServiceV2
from extensions import db
from core import get_logger
from schemas import (
    WorkflowInitRequest,
    WorkflowInitResponse,
    WorkflowExecutionListResponse,
    WorkflowExecutionDetailResponse,
    ErrorResponse
)

logger = get_logger(__name__)

class WorkflowController:

    @staticmethod
    def get_executions() -> tuple[Response, HTTPStatus]:
        """Get paginated workflow executions"""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 10, type=int)

            service = WorkflowServiceV2(db_session=db.session)
            result = service.get_workflow_executions(page, per_page)

            # Validate response with Pydantic schema
            validated_response = WorkflowExecutionListResponse(**result)
            return jsonify(validated_response.model_dump(mode='json')), HTTPStatus.OK
        except Exception as e:
            logger.exception(f"Error getting workflow executions: {e}")
            error = ErrorResponse(
                error="Internal server error",
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
            return jsonify(error.model_dump()), HTTPStatus.INTERNAL_SERVER_ERROR

    @staticmethod
    def get_execution_detail(execution_id: int) -> tuple[Response, HTTPStatus]:
        """Get execution detail with steps and logs"""
        try:
            service = WorkflowServiceV2(db_session=db.session)
            result = service.get_execution_detail(execution_id)

            # Validate response with Pydantic schema
            validated_response = WorkflowExecutionDetailResponse(**result)
            return jsonify(validated_response.model_dump(mode='json')), HTTPStatus.OK
        except Exception as e:
            logger.exception(f"Error getting execution detail for {execution_id}: {e}")
            error = ErrorResponse(
                error="Internal server error",
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
            return jsonify(error.model_dump()), HTTPStatus.INTERNAL_SERVER_ERROR

    @staticmethod
    def stream_execution(execution_id: int) -> Response:
        """Stream execution updates via Server-Sent Events - Lightweight version"""
        stream_id = str(uuid.uuid4())[:8]  # Short unique ID for this stream

        @stream_with_context
        def generate():
            print(f"SSE [{stream_id}]: New connection opened for execution {execution_id}")

            last_steps_hash = None
            iteration = 0
            max_iterations = 500
            client_disconnected = False

            try:
                while iteration < max_iterations and not client_disconnected:
                    iteration += 1

                    try:
                        # print(f"SSE [{stream_id}]: Iteration {iteration} for execution {execution_id}")
                        service = WorkflowServiceV2(db_session=db.session)
                        result = service.get_execution_status_updates(execution_id)
                        execution = result['execution']
                        steps = result['steps']

                        # Create a hash of all step statuses to detect ANY step change
                        # This is more reliable than execution.updated_at for detecting step updates
                        steps_status_string = '|'.join([
                            f"{s['step_execution']['step_order']}:{s['step_execution']['execution_status']}"
                            for s in steps
                        ])
                        current_steps_hash = hash(steps_status_string)

                        # Always send on first iteration, or when steps change
                        should_send = (iteration == 1) or (current_steps_hash != last_steps_hash)

                        if should_send:
                            print(f"SSE [{stream_id}]: Sending update for execution {execution_id}, status: {execution['execution_status']}, steps_hash: {current_steps_hash}")
                            yield f"data: {json.dumps(result)}\n\n"
                            last_steps_hash = current_steps_hash
                        else:
                            # Send heartbeat comment (SSE format: lines starting with : are ignored by client)
                            # This helps detect client disconnections faster
                            yield f": heartbeat {iteration}\n\n"

                        # Check if execution finished
                        execution_status = execution['execution_status']
                        if execution_status in ['completed', 'failed', 'cancelled', 'timeout']:
                            print(f"SSE [{stream_id}]: Execution {execution_id} finished with status {execution['execution_status']}")
                            yield f"data: {json.dumps({'status': 'finished', 'data': result})}\n\n"
                            break

                        time.sleep(0.5)

                    except GeneratorExit:
                        print(f"SSE [{stream_id}]: Client disconnected (GeneratorExit) from execution {execution_id}")
                        client_disconnected = True
                        break
                    except (BrokenPipeError, ConnectionResetError, IOError) as e:
                        print(f"SSE [{stream_id}]: Client connection lost (network error) from execution {execution_id}: {type(e).__name__}")
                        client_disconnected = True
                        break
                    except Exception as e:
                        print(f"SSE [{stream_id}] Error: {e}")
                        import traceback
                        traceback.print_exc()
                        error_event = {"error": str(e), "status": "error"}
                        yield f"data: {json.dumps(error_event)}\n\n"
                        break

                # Timeout
                if iteration >= max_iterations:
                    print(f"SSE [{stream_id}]: Timeout for execution {execution_id}")
                    yield f"data: {json.dumps({'status': 'timeout'})}\n\n"

            finally:
                print(f"SSE [{stream_id}]: Connection closed for execution {execution_id}")

        response = Response(generate(), mimetype='text/event-stream')
        response.headers['Cache-Control'] = 'no-cache'
        response.headers['X-Accel-Buffering'] = 'no'
        response.headers['Connection'] = 'keep-alive'
        return response

    @staticmethod
    def _execute_workflow(app, workflow_id: int, execution_id: int, total_steps: int, steps_order: list, data: dict):
        """
        Execute workflow in background thread using new modular architecture.

        This method now delegates to the WorkflowExecutor class, which handles
        all execution logic in a clean, testable, and extensible way.
        """
        with app.app_context():
            # Import here to avoid circular imports
            from workflows import execute_workflow_sync

            # Execute workflow using new modular architecture
            # All logic is now in workflows package for better organization
            execute_workflow_sync(
                workflow_id=workflow_id,
                execution_id=execution_id,
                total_steps=total_steps,
                steps_order=steps_order,
                input_data=data
            )

    @staticmethod
    def init_flow() -> tuple[Response, HTTPStatus]:
        if not request.is_json:
            error = ErrorResponse(
                error="Request must be JSON",
                status=HTTPStatus.BAD_REQUEST
            )
            return jsonify(error.model_dump()), HTTPStatus.BAD_REQUEST

        # Validate input with Pydantic schema (WorkflowInitRequest accepts any JSON)
        try:
            request_data = WorkflowInitRequest(**request.get_json())
            data: dict = request_data.model_dump()
        except Exception as e:
            logger.exception(f"Error validating request data: {e}")
            error = ErrorResponse(
                error="Invalid request data",
                status=HTTPStatus.BAD_REQUEST,
                details={"validation_error": str(e)}
            )
            return jsonify(error.model_dump()), HTTPStatus.BAD_REQUEST

        # Create service instance with dependency injection
        service = WorkflowServiceV2(db_session=db.session)

        try:
            workflow = service.get_workflow_id()
        except Exception as e:
            logger.exception(f"Error getting workflow ID: {e}")
            error = ErrorResponse(
                error="Internal server error",
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
            return jsonify(error.model_dump()), HTTPStatus.INTERNAL_SERVER_ERROR

        workflow_id: int = workflow["id"]
        logger.debug(f"Starting workflow {workflow_id}")

        try:
            total_steps_dict = service.get_workflow_total_steps(workflow_id)
        except Exception as e:
            logger.exception(f"Error getting workflow total steps: {e}")
            error = ErrorResponse(
                error="Internal server error",
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
            return jsonify(error.model_dump()), HTTPStatus.INTERNAL_SERVER_ERROR

        total_steps = total_steps_dict["total_steps"]
        logger.debug(f"Workflow has {total_steps} total steps")

        try:
            steps_order = service.get_workflow_steps_order(workflow_id)
        except Exception as e:
            logger.exception(f"Error getting workflow steps order: {e}")
            error = ErrorResponse(
                error="Internal server error",
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
            return jsonify(error.model_dump()), HTTPStatus.INTERNAL_SERVER_ERROR

        logger.debug(f"Retrieved {len(steps_order)} steps in order")

        try:
            execution_info = service.create_workflow_execution(workflow_id, total_steps, data)
        except Exception as e:
            logger.exception(f"Error creating workflow execution: {e}")
            error = ErrorResponse(
                error="Internal server error",
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
            return jsonify(error.model_dump()), HTTPStatus.INTERNAL_SERVER_ERROR

        execution_id: int = execution_info["id"]
        logger.info(f"Created workflow execution {execution_id} for workflow {workflow_id}")

        for step in steps_order:
            try:
                step_id: int = step["step_id"]
                step_order: int = step["step_order"]
                service.create_step_execution(execution_id, step_id, step_order)
            except Exception as e:
                logger.exception(f"Error creating step execution for step {step_id}: {e}")
                error = ErrorResponse(
                    error="Internal server error",
                    status=HTTPStatus.INTERNAL_SERVER_ERROR
                )
                return jsonify(error.model_dump()), HTTPStatus.INTERNAL_SERVER_ERROR

        # Start workflow execution in background thread
        thread = threading.Thread(
            target=WorkflowController._execute_workflow,
            args=(current_app._get_current_object(), workflow_id, execution_id, total_steps, steps_order, data)
        )
        thread.daemon = True
        thread.start()

        # Return immediately with execution info
        res = {
            "message": "Workflow execution started",
            "execution_id": execution_id
        }
        return jsonify( WorkflowInitResponse.model_validate(res).model_dump(mode='json') ), HTTPStatus.ACCEPTED
