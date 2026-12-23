JOB ORBIT — AUTOMATED WEBSITE PACKAGE

CONTENTS
- index.html: Job Orbit website (orange, black, yellow and white branding)
- assets/job-orbit-brand-banner.png: your Job Orbit logo/banner
- update_jobs.py: collects recent public job-search feed items for six destinations
- .github/workflows/update-jobs.yml: runs automatically each day and can be run manually

INSTALL / REPLACE YOUR CURRENT WEBSITE
1. Download and extract this ZIP.
2. Open your GitHub repository: joborbitglobal/joborbitglobal.github.io (or the repository you created for Job Orbit).
3. Upload ALL files and folders from this package to the repository root. Keep the .github/workflows folder and its update-jobs.yml file. Choose to replace existing files when GitHub asks.
4. Commit the changes to your default branch (usually main).
5. In the repository, open Settings > Pages. Select Deploy from a branch, choose main and / (root), then Save, if Pages is not already enabled.
6. Open the Actions tab. If workflows are disabled, enable them. Select “Update Job Orbit listings” and click Run workflow for the first refresh.
7. After it succeeds, open your GitHub Pages website and refresh. Daily refresh is scheduled at 03:17 UTC (07:17 UAE time).

IMPORTANT LIMITATIONS / TRANSPARENCY
- This free version uses public Google News RSS search results to discover job-related articles. It does NOT have a direct feed/API agreement with employers or governments.
- Results can include news, duplicated, expired or irrelevant items. They are not verified live vacancies. Always inspect the original publisher link.
- Visa sponsorship, employer-paid work permits, free flights, accommodation and zero-fee recruitment are NOT confirmed by this feed. Check each employer's official advert and contract.
- The website does not claim to guarantee jobs, visas or placements. Success Stories are a placeholder area and do not contain invented testimonials.
- No paid API key or third-party subscription is required for this setup. GitHub Actions usage is subject to GitHub's current free-plan limits.

If GitHub Pages uses a different repository or branch, upload the files to the repository/branch configured in Settings > Pages.
