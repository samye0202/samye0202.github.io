# Unfinished&Becoming

一个关于产品、心理学、用户体验、人工智能与生活的个人数字空间。

## 目录与内容维护

- `content/site.json`：站点名称、作者、域名和栏目。
- `content/entries.json`：作品、随想、实验的标题、标签、摘要、正文段落和发布状态。
- `src/`：已确认的首页插图、页面样式。
- `build.py`：将内容与模板生成静态网页，Python 3.9+，无需安装依赖。
- `test_site.py`：检查生成的内部链接、标题和 sitemap。
- `docs/`：已生成的可部署网站。**不要在这里长期编辑内容**，下次构建会覆盖它。

### 本地浏览

解压后在文件管理器中双击 `docs/index.html`，所有栏目及内容链接均采用相对路径。也可在本目录运行 `python -m http.server 8000 --directory docs`，打开 `http://localhost:8000/`。

### 更新内容

编辑 `content/entries.json`，遵循已有字段结构。`slug` 是稳定的英文 URL 路径；`body` 是正文段落数组；`published: false` 的详情仍可访问，但设置 noindex，且不进入站点地图（不是保密权限）。示例选题、实验规划和作者介绍均需要作者审核；不要提交未授权内容、内部资料、个人隐私或密钥。新增文章后运行：

```sh
python build.py
python test_site.py
```

如更换域名，修改 `content/site.json` 中的 `base_url` 并重新构建；如果正式启用独立域名，应另行配置 DNS、GitHub Pages 与旧 URL 的重定向。

## GitHub Pages 部署

1. 在 https://github.com/new 创建公开仓库 `samye0202.github.io`，初始化 README，默认分支 main。
2. 将解压后的 `unfinished-becoming-site` 文件夹**里面的所有文件和子文件夹**上传至仓库根目录，保留目录结构（包含 `docs/.nojekyll`）。可使用 GitHub 网页 Upload files 或 GitHub Desktop。
3. 在仓库 Settings → Pages 中，Source 选择 Deploy from a branch；Branch 选择 main，目录选择 /docs，Save。
4. 部署成功后访问 https://samye0202.github.io/。若路径或设置发生变化，检查 Pages 状态。

初期使用纯静态 HTML/CSS 和 Python 生成器，而非引入 Astro/Node 依赖。没有后台、用户登录、分析埋点或实际 GEO 监测；已配置基础元信息、canonical、robots.txt 和 sitemap.xml，收录与 AI 引用尚未验证。
