from django.conf import settings

def site_info(request):
    """提供站点信息给模板"""
    return {
        'site_name': getattr(settings, 'SITE_NAME', 'Qi System'),
    }