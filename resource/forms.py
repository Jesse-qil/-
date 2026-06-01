from django import forms
from .models import Resource

class ResourceForm(forms.ModelForm):
    tags = forms.CharField(max_length=200, required=False, label='标签', help_text='多个标签用逗号分隔', widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Resource
        fields = ['title', 'description', 'file', 'category', 'tags', 'required_integral']
        labels = {
            'title': '标题',
            'description': '描述',
            'file': '文件',
            'category': '分类',
            'required_integral': '所需积分',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '输入资源描述...'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'required_integral': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }
        help_texts = {
            'file': '支持上传 PDF、DOC、DOCX、PPT、PPTX、XLS、XLSX、ZIP、RAR、MP4、MP3 格式，文件大小不超过 100MB',
            'required_integral': '下载该资源需要消耗的积分，0 表示免费'
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # 检查文件大小，限制在100MB以内
            max_size = 100 * 1024 * 1024  # 100MB
            if file.size > max_size:
                raise forms.ValidationError(f'文件大小不能超过{max_size/1024/1024}MB')
            # 允许的文件类型
            allowed_types = [
                # 文档
                'txt', 'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx',
                # 图片
                'jpg', 'jpeg', 'png', 'gif', 'svg',
                # 压缩文件
                'zip', 'rar', '7z',
                # 代码文件
                'py', 'java', 'c', 'cpp', 'js', 'html', 'css', 'json', 'xml',
                # 其他
                'md', 'markdown', 'rtf'
            ]
            file_ext = file.name.split('.')[-1].lower()
            if file_ext not in allowed_types:
                raise forms.ValidationError(f'不支持的文件类型，请上传以下类型的文件：{allowed_types}')
        return file

    def clean_tags(self):
        tags_input = self.cleaned_data.get('tags', '')
        tag_list = [tag.strip() for tag in tags_input.split(',') if tag.strip()]

        tags = []
        for tag_name in tag_list:
            tag, created = Tag.objects.get_or_create(name=tag_name)
            tags.append(tag)

        return tags