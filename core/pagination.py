from rest_framework.pagination import PageNumberPagination

class GeneralPagination(PageNumberPagination):
    page_size = 10                     # default element sayı
    page_size_query_param = 'page_size'  # istəyə bağlı element sayı dəyişə bilər
    max_page_size = 50                 # maksimum limit


class ReviewPagination(PageNumberPagination):
    page_size = 10 # Hər səhifədə 10 rəy
    page_size_query_param = 'page_size' # URL-də page_size-ı dəyişmək üçün
    max_page_size = 100 # Maksimum səhifə ölçüsü