from rest_framework.views import APIView
from rest_framework.response import Response
from .route_logic import plan

class RoutePlanView(APIView):
    def post(self, request):
        data = request.data
        result = plan(data)
        if "error" in result:
            return Response(result, status=400)
        return Response(result)
