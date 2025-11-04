from django.core.paginator import Paginator


def get_paged_data(objlist, objkey, currentPage, perPage=10):
    paginer = Paginator(objlist, per_page=perPage)
    page = paginer.get_page(currentPage)
    return {
        objkey: page.object_list,
        "result_count": paginer.count,
        "page_count": paginer.num_pages,
        "page_number": page.number,
        "has_previous": page.has_previous(),
        "previous_page_number": page.previous_page_number() if page.has_previous() else 0,
        "has_next": page.has_next(),
        "next_page_number": page.next_page_number() if page.has_next() else 0
    }
