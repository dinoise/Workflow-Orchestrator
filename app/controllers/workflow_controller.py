from flask import jsonify, request, current_app
from http import HTTPStatus

from flask.wrappers import Response

from services import WorkflowService

class WorkflowController:

    @staticmethod
    def init_flow() -> tuple[Response, HTTPStatus]:
        print("loool")
        try:
            workflow_id = WorkflowService.get_workflow()
        except Exception as e:
            print(e)
            return jsonify({"error": "Internal server error"}), HTTPStatus.INTERNAL_SERVER_ERROR

        print(f"workflow_id {workflow_id}")

        return jsonify({"dummy": "lol"}), HTTPStatus.OK
