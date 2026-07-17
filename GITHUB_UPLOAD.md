# GitHub 上传与版本控制

## 首次初始化

```powershell
git init
git add .
git commit -m "Initial project commit"
git branch -M main
```

## 关联 GitHub 远程仓库

先在 GitHub 新建一个空仓库，不要勾选自动创建 README。然后执行：

```powershell
git remote add origin https://github.com/<your-name>/<your-repo>.git
git push -u origin main
```

## 日常提交

```powershell
git status
git add .
git commit -m "Describe your change"
git push
```

## 上传前检查

```powershell
git status --short
git check-ignore -v .env outputs/ derived_data/ 支持材料/ 全部数据/ 参考项目/
```

`.env`、运行输出、本地数据、原始支持材料和参考项目默认不会上传。如需上传脱敏样例数据，建议新建 `sample_data/` 并只放可公开的小样本。
