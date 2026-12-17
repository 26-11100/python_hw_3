# Blog · Django 小项目（19-1 / 19-5）

用 Django 写的一个极简博客：任何人都能看帖，只有注册用户能发帖、改帖，且只能改自己的。

## 环境

Python 3.11.18 / Django 5.2.20

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

浏览器打开 http://127.0.0.1:8000/ 即可。

## 结构

```
BlogSite/
├── manage.py
├── Blog/                项目配置（settings.py、urls.py）
├── blogs/               应用
│   ├── models.py        BlogPost(title, text, date_added, author)
│   ├── views.py         index / new_post / edit_post
│   ├── forms.py         BlogPostForm
│   ├── urls.py          /、/new/、/edit/<id>/
│   ├── admin.py         注册 BlogPost 到后台
│   └── tests.py         7 个测试
└── templates/           base.html、blogs/*.html、registration/login.html
```

## 功能（对应 19-1）

- 模型 `BlogPost`：`title`、`text`、`date_added`（自动）、`author`（外键）
- 超级用户 `admin`（密码 `admin12345`），已通过 admin 后台发过 2 条示例帖
- 首页 `/` 按时间倒序显示全部帖子
- `/new/` 发新帖表单、`/edit/<id>/` 编辑表单

## 权限（对应 19-5）

- 首页对所有人公开
- `new_post`、`edit_post` 都加了 `@login_required`，未登录会被跳转到 `/accounts/login/`
- 编辑前先检查 `post.author == request.user`，不是作者直接返回 403
- 作者信息由视图里的 `post.author = request.user` 写入，不依赖表单提交

## 测试

```bash
python manage.py test blogs
```

7 个测试：公开可见、按时间倒序、未登录不能发帖、登录可发帖、未登录不能改、作者可改、非作者 403。
