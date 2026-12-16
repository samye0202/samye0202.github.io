# Unfinished&Becoming

一个关于产品、心理学、用户体验、人工智能与生活的个人数字空间。

## 目录与内容维护

- `content/site.json`：站点名称、作者、域名和栏目。
- `content/entries.json`：作品、随想、实验的标题、标签、摘要、正文段落和发布状态。
- `content/about.json`：关于页正式文案。版式在 `src/about.html`，肖像和专用样式在 `src/about/`。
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

在公开仓库 `samye0202/samye0202.github.io` 的 Settings → Pages → Build and deployment 中，将 Source 设为 **GitHub Actions**。

开发分支向 `main` 提交 PR 时，Pages 工作流会重新生成网站、运行测试，并检查提交的 `docs/` 与生成结果是否一致。维护者确认后合并，工作流才会从主分支发布；也可在 Actions → Pages 中选择 main 手动重新运行。

部署成功后，在工作流的 github-pages 环境中打开 https://samye0202.github.io/ 。验证首页、栏目、任一详情页及多层无效路径的 404 返回链接。发布内容的自引用 canonical 与 sitemap 使用该域名；草稿详情可通过链接阅读，但带有 noindex。GEO 收录和引用情况需要上线后另行观测。
