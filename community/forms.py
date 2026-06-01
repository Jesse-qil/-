from django import forms
from markdownx.fields import MarkdownxFormField
from .models import Content

class ContentForm(forms.ModelForm):
    content = MarkdownxFormField(label='内容', widget=forms.Textarea(attrs={'rows': 15, 'placeholder': '写下你的内容...'}))
    tags = forms.CharField(label='标签', max_length=255, required=False, 
                          widget=forms.TextInput(attrs={'placeholder': '用逗号分隔多个标签，如：Python, Django'}))
    
    class Meta:
        model = Content
        fields = ['category', 'type', 'title', 'content', 'tags', 'status']
        labels = {
            'category': '分类',
            'type': '内容类型',
            'title': '标题',
            'status': '状态',
        }
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '输入标题'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
