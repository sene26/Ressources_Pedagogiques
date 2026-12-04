from rest_framework.pagination import PageNumberPagination


class PaginationStandard(PageNumberPagination):
    page_size = 25
    page_size_query_param = "taille"
    max_page_size = 200
