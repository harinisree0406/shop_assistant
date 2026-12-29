from rest_framework import viewsets, filters, serializers
from .models import Shop
from .serializers import ShopSerializer


class ShopViewSet(viewsets.ModelViewSet):
    queryset = Shop.objects.all()
    serializer_class = ShopSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['distance', 'rating', 'name']

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        number = serializers.DecimalField(max_digits=5, decimal_places=2)

        if params.get('type'):
            queryset = queryset.filter(type=params['type'])
        if params.get('max_distance'):
            value = number.run_validation(params['max_distance'])
            queryset = queryset.filter(distance__lte=value)
        if params.get('min_rating'):
            value = number.run_validation(params['min_rating'])
            queryset = queryset.filter(rating__gte=value)
        return queryset