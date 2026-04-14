from rest_framework.pagination import PageNumberPagination, CursorPagination


class StandardPagination(PageNumberPagination):
    """Pagination standard : ?page=2&size=20"""
    page_size = 10
    page_size_query_param = 'size'
    max_page_size = 100


class PerformantePagination(CursorPagination):
    """Pagination par curseur : très performante pour grands datasets."""
    page_size = 10
    ordering = '-date_creation'
