// 检查本地存储的主题设置
const savedTheme = localStorage.getItem('theme');
if (savedTheme === 'day') {
    document.body.classList.add('day');
    document.getElementById('themeToggle').classList.add('day');
}

// 添加切换按钮点击事件
const themeToggleBtn = document.getElementById('themeToggle');
themeToggleBtn.addEventListener('click', () => {
    document.body.classList.toggle('day');
    themeToggleBtn.classList.toggle('day');
    // 保存主题设置到本地存储
    const currentTheme = document.body.classList.contains('day') ? 'day' : 'night';
    localStorage.setItem('theme', currentTheme);
});