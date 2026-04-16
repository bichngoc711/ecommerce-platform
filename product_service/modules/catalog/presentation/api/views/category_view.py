from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from ..serializers.category_serializer import CategorySerializer
from ....infrastructure.models.category_model import CategoryModel

class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    queryset = CategoryModel.objects.filter(is_active=True, parent=None)
    
    def get_queryset(self):
        queryset = super().get_queryset()
        parent_id = self.request.query_params.get('parent_id')
        if parent_id:
            queryset = CategoryModel.objects.filter(is_active=True, parent_id=parent_id)
        return queryset

class CategoryDetailView(generics.RetrieveAPIView):
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    queryset = CategoryModel.objects.filter(is_active=True)

class CategoryTreeView(APIView):
    
    def get(self, request):
        categories = CategoryModel.objects.filter(is_active=True, parent=None)
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)