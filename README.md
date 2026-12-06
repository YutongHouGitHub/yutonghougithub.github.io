# 用 LaTeX 编辑个人主页

用文本编辑器打开以下四个源文件，在 `\begin{document}` 和 `\end{document}` 之间修改英文正文。

| 源文件 | 页面 |
| --- | --- |
| News.tex | 按日期倒序排列的近况和报道。每条动态用一个 `\item`。 |
| Home.tex | 姓名、头像、简介、联系方式、研究方向、会员信息和媒体报道 |
| Education.tex | 学校、学历、奖学金和荣誉 |
| Research.tex | Project 和 Publication |

保存后双击 **Update-Website.cmd**。它调用 Python 3 和 TeX Live 的 make4ht 编译四页，成功后会打开首页。也可在项目文件夹运行 `python tools/build.py`。首次编译可能需要一点时间。日常只编辑上述四个 .tex 文件；生成的 HTML 用于预览和发布。

## 常用写法

空一行开始新段落。一级栏目用 `\section*{Project}`，小标题用 `\subsection*{Heat Transfer}`，斜体用 `\emph{Journal Name}`，链接用 `\href{网址}{显示文字}`。

例如，在 Research.tex 的对应小标题下新增一段：

```latex
[J4] Hou et al. (2027). Article title.
\emph{Journal Name}, volume, article number.
\href{https://doi.org/YOUR-DOI}{DOI}.
```

列表使用 `\begin{itemize}`、`\item` 和 `\end{itemize}`。百分号、与号、下划线在普通正文中分别写作 `\%`、`\&`、`\_`。图片放在 static/assets 中，Home.tex 使用 `\includegraphics` 指定头像和宽度。

网站的共同布局在 tools/page.html，样式在 static/css。若使用本地预览服务，在网站目录运行 `python -m http.server 8765 --bind 127.0.0.1`，访问 http://127.0.0.1:8765/ ，每次更新网页后刷新即可。
