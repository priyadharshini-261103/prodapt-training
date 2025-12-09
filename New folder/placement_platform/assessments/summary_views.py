# In your summary_views.py

from .services.summary_generator import generate_summary_local
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions


class SummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        analytics_data = request.data.get("analytics_data")
        stakeholder = request.data.get("stakeholder", "student")
        use_local = request.data.get("use_local", False)  # Example flag to switch

        if not analytics_data:
            return Response({"detail": "analytics_data is required"}, status=400)

        if use_local:
            summary = generate_summary_local(analytics_data, stakeholder)
        else:
            summary = generate_summary_local(analytics_data, stakeholder)

        return Response({"summary": summary})
