import uuid
import json
import time
import requests
import time
import threading

from flask import jsonify, request, current_app, stream_with_context
from http import HTTPStatus

from flask.wrappers import Response

from services import WorkflowService

class WorkflowController:

    @staticmethod
    def get_executions() -> tuple[Response, HTTPStatus]:
        """Get paginated workflow executions"""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 10, type=int)

            result = WorkflowService.get_workflow_executions(page, per_page)
            return jsonify(result), HTTPStatus.OK
        except Exception as e:
            print(e)
            return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

    @staticmethod
    def get_execution_detail(execution_id: int) -> tuple[Response, HTTPStatus]:
        """Get execution detail with steps and logs"""
        try:
            result = WorkflowService.get_execution_detail(execution_id)
            return jsonify(result), HTTPStatus.OK
        except Exception as e:
            print(e)
            return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

    @staticmethod
    def stream_execution(execution_id: int) -> Response:
        """Stream execution updates via Server-Sent Events - Lightweight version"""
        stream_id = str(uuid.uuid4())[:8]  # Short unique ID for this stream

        @stream_with_context
        def generate():
            print(f"SSE [{stream_id}]: New connection opened for execution {execution_id}")

            last_steps_hash = None
            iteration = 0
            max_iterations = 100
            client_disconnected = False

            try:
                while iteration < max_iterations and not client_disconnected:
                    iteration += 1

                    try:
                        # print(f"SSE [{stream_id}]: Iteration {iteration} for execution {execution_id}")
                        result = WorkflowService.get_execution_status_updates(execution_id)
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
        """Execute workflow in background thread"""
        with app.app_context():
            # Initialize counters
            completed_steps_count = 0
            failed_steps_count = 0
            skipped_steps_count = 0

            for step in steps_order:
                step_id: int = step["step_id"]
                step_order: int = step["step_order"]

                try:
                    step_execution = WorkflowService.update_step_execution(execution_id, step_order, 'running')
                except Exception as e:
                    print(e)
                    return

                print(f"step_execution {step_execution}")

                try:
                    workflow_step = WorkflowService.get_workflow_step_by_id(step_id)
                except Exception as e:
                    print(e)
                    return

                print(f"workflow_step {workflow_step}")
                n8n_workflow_url = workflow_step["n8n_workflow_url"]

                start_time = time.time()

                try:
                    n8n_res: requests.Response = requests.post(n8n_workflow_url, json=data)
                    n8n_res.raise_for_status()

                    execution_time_ms = int((time.time() - start_time) * 1000)
                    res_json = n8n_res.json()

                    WorkflowService.update_step_execution(
                        execution_id, step_order, "success",
                        execution_time_ms, n8n_workflow_url, data, res_json
                    )

                    WorkflowService.create_step_execution_log(
                        execution_id, step_order, "info",
                        f"Step completed successfully in {execution_time_ms}ms"
                    )

                    # Increment completed steps counter
                    completed_steps_count += 1

                    # Update workflow execution progress
                    progress = (completed_steps_count / total_steps) * 100
                    WorkflowService.update_workflow_execution(
                        execution_id=execution_id,
                        completed_steps=completed_steps_count,
                        progress_percentage=progress
                    )

                except requests.RequestException as e:
                    execution_time_ms = int((time.time() - start_time) * 1000)

                    error_response = {}
                    if e.response is not None:
                        try:
                            error_response = e.response.json()
                        except:
                            error_response = {"error_text": e.response.text}
                    else:
                        error_response = {"error": str(e)}

                    WorkflowService.update_step_execution(
                        execution_id, step_order, "failed",
                        execution_time_ms, n8n_workflow_url, data, error_response
                    )

                    WorkflowService.create_step_execution_log(
                        execution_id, step_order, "error",
                        f"Step failed after {execution_time_ms}ms: {str(e)}"
                    )

                    # Increment failed steps counter
                    failed_steps_count += 1

                    # Cancel remaining steps
                    WorkflowService.cancel_remaining_steps(execution_id, step_order)

                    # Calculate skipped steps (remaining steps that were cancelled)
                    skipped_steps_count = total_steps - completed_steps_count - failed_steps_count

                    # Progress only counts completed steps, not failed or skipped
                    progress = (completed_steps_count / total_steps) * 100
                    WorkflowService.update_workflow_execution(
                        execution_id=execution_id,
                        execution_status='failed',
                        completed_steps=completed_steps_count,
                        failed_steps=failed_steps_count,
                        skipped_steps=skipped_steps_count,
                        progress_percentage=progress,
                        error_message=f"Workflow stopped at step {step_order}: {str(e)}"
                    )

                    return

                except Exception as e:
                    execution_time_ms = int((time.time() - start_time) * 1000)

                    WorkflowService.update_step_execution(
                        execution_id, step_order, "failed",
                        execution_time_ms, n8n_workflow_url, data, {"error": str(e)}
                    )

                    WorkflowService.create_step_execution_log(
                        execution_id, step_order, "error",
                        f"Step failed after {execution_time_ms}ms: {str(e)}"
                    )

                    # Increment failed steps counter
                    failed_steps_count += 1

                    # Cancel remaining steps
                    WorkflowService.cancel_remaining_steps(execution_id, step_order)

                    # Calculate skipped steps (remaining steps that were cancelled)
                    skipped_steps_count = total_steps - completed_steps_count - failed_steps_count

                    # Progress only counts completed steps, not failed or skipped
                    progress = (completed_steps_count / total_steps) * 100
                    WorkflowService.update_workflow_execution(
                        execution_id=execution_id,
                        execution_status='failed',
                        completed_steps=completed_steps_count,
                        failed_steps=failed_steps_count,
                        skipped_steps=skipped_steps_count,
                        progress_percentage=progress,
                        error_message=f"Workflow stopped at step {step_order}: {str(e)}"
                    )

                    return

            # Update workflow execution status to completed
            WorkflowService.update_workflow_execution(
                execution_id=execution_id,
                execution_status='completed',
                completed_steps=completed_steps_count,
                failed_steps=failed_steps_count,
                skipped_steps=skipped_steps_count,
                progress_percentage=100.0
            )

    @staticmethod
    def init_flow() -> tuple[Response, HTTPStatus]:
        if not request.is_json:
            return jsonify({
                "status": HTTPStatus.BAD_REQUEST,
                "error": "Request must be JSON"
            }), HTTPStatus.BAD_REQUEST

        data: dict = request.get_json()

        try:
            workflow = WorkflowService.get_workflow_id()
        except Exception as e:
            print(e)
            return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

        workflow_id: int = workflow["id"]
        print(f"workflow_id {workflow_id}")

        try:
            total_steps_dict = WorkflowService.get_workflow_total_steps(workflow_id)
        except Exception as e:
            print(e)
            return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

        total_steps = total_steps_dict["total_steps"]
        print(f"total_steps {total_steps}")

        try:
            steps_order = WorkflowService.get_workflow_steps_order(workflow_id)
        except Exception as e:
            print(e)
            return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

        print(f"steps_order {steps_order}")

        try:
            execution_info = WorkflowService.create_workflow_execution(workflow_id, total_steps, data)
        except Exception as e:
            print(e)
            return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

        print(f"execution_info {execution_info}")
        execution_id: int = execution_info["id"]
        print(f"execution_id {execution_id}")

        for step in steps_order:
            try:
                step_id: int = step["step_id"]
                step_order: int = step["step_order"]
                WorkflowService.create_step_execution(execution_id, step_id, step_order)
            except Exception as e:
                print(e)
                return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

        # Start workflow execution in background thread
        thread = threading.Thread(
            target=WorkflowController._execute_workflow,
            args=(current_app._get_current_object(), workflow_id, execution_id, total_steps, steps_order, data)
        )
        thread.daemon = True
        thread.start()

        # Return immediately with execution info
        return jsonify({
            "message": "Workflow execution started",
            "execution_id": execution_id
        }), HTTPStatus.ACCEPTED
