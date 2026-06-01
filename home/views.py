from django.shortcuts import render
from django.http import HttpResponse
import logging
from Qi.recommendation import get_hot_content

# Configure logging
logger = logging.getLogger(__name__)

def index_view(request):
    logger.info("Home view called")
    hot_content = get_hot_content(10)  # 获取热门内容
    
    context = {
        'hot_content': hot_content
    }
    return render(request, 'home/index.html', context)

def test_view(request):
    return HttpResponse("Hello, World!")

