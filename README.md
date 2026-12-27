# Bản Tin Tổng Hợp Tuần (GitHub Pages + GitHub Actions)

1. Giải nén `weekly-news-github-deploy-v2.zip` vào thư mục repo.
2. Đẩy code lên nhánh `main`:
   ```bash
   git init
   git add .
   git commit -m "feat: deploy weekly news webapp"
   git branch -M main
   git remote add origin https://github.com/<USERNAME>/<REPO>.git
   git push -u origin main
   ```
3. Bật **Settings → Actions → General → Workflow permissions → Read and write permissions**.
4. Bật **Settings → Pages → Source → Deploy from a branch (`main`, `/ (root)`)**.
5. Vào **Actions → Daily News RSS Sync → Run workflow**.
