import requests
import time

from flask import jsonify, request, current_app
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

        for step in steps_order:
            step_id: int = step["step_id"]
            step_order: int = step["step_order"]

            try:
                step_execution = WorkflowService.update_step_execution(execution_id, step_order, 'running')
            except Exception as e:
                print(e)
                return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

            print(f"step_execution {step_execution}")

            try:
                workflow_step = WorkflowService.get_workflow_step_by_id(step_id)
            except Exception as e:
                print(e)
                return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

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

                # Cancel remaining steps
                WorkflowService.cancel_remaining_steps(execution_id, step_order)

                # Update workflow execution status to failed
                WorkflowService.update_workflow_execution(
                    execution_id=execution_id,
                    execution_status='failed',
                    failed_steps=1,
                    error_message=f"Workflow stopped at step {step_order}: {str(e)}"
                )

                return jsonify({"message": "Flujo completado con errores", "failed_step": step_order}), HTTPStatus.FAILED_DEPENDENCY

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

                # Cancel remaining steps
                WorkflowService.cancel_remaining_steps(execution_id, step_order)

                # Update workflow execution status to failed
                WorkflowService.update_workflow_execution(
                    execution_id=execution_id,
                    execution_status='failed',
                    failed_steps=1,
                    error_message=f"Workflow stopped at step {step_order}: {str(e)}"
                )

                return jsonify({"message": "Flujo completado con errores", "failed_step": step_order}), HTTPStatus.FAILED_DEPENDENCY


        # Update workflow execution status to completed
        WorkflowService.update_workflow_execution(
            execution_id=execution_id,
            execution_status='completed',
            completed_steps=total_steps
        )

        return jsonify({"message": "Flujo completado sin errores"}), HTTPStatus.OK
