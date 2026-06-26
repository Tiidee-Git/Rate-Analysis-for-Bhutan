# GitHub Pages Setup Guide

## 🌐 Enable GitHub Pages for Your Landing Site

Your professional landing page is now ready! Follow these steps to enable GitHub Pages and publish your site.

### Option 1: Via GitHub Web Interface (Recommended)

1. **Go to Repository Settings**
   - Open: https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/settings

2. **Navigate to Pages**
   - Click on **"Pages"** in the left sidebar
   
3. **Configure Pages**
   - **Source:** Select `Deploy from a branch`
   - **Branch:** Select `main`
   - **Folder:** Select `/docs`
   - Click **Save**

4. **Wait for Deployment**
   - GitHub will build and deploy your site in 1-2 minutes
   - You'll see a notification: "Your site is live at `https://tiidee-git.github.io/Rate-Analysis-for-Bhutan/`"

### Option 2: Via GitHub CLI

```bash
# Requires admin access and appropriate permissions
gh repo edit Tiidee-Git/Rate-Analysis-for-Bhutan \
  --enable-pages \
  --pages-source-branch main \
  --pages-source-path /docs
```

---

## 📝 What's in Your Landing Page

### Files Created

```
docs/
├── index.html        # Main landing page (40KB+)
├── styles.css        # Professional responsive styling
├── script.js         # Interactive features & animations
├── DATABASE_SCHEMA.md # Database documentation
└── PROJECT_OVERVIEW.md # Complete project overview
```

### Page Sections

1. **Hero Section** - Eye-catching headline and CTA
2. **Features** - 6 key features with icons
3. **How It Works** - 4-step workflow visualization
4. **Technology Stack** - Backend, Frontend, Database, Infrastructure, AI, Deployment
5. **Quick Start** - Docker and manual setup instructions
6. **API Endpoints** - Reference for 6 main API endpoints
7. **Documentation Links** - Links to all guides
8. **Rate Formula** - BSR 2026 calculation breakdown
9. **Project Statistics** - Key metrics (15+ endpoints, 7 tables, etc.)
10. **Call-to-Action** - GitHub and Fork buttons
11. **Footer** - Links and copyright

### Features

- ✅ **Responsive Design** - Works on desktop, tablet, mobile
- ✅ **Modern Styling** - Professional blue/teal color scheme
- ✅ **Smooth Animations** - Fade-in effects on scroll
- ✅ **Interactive Navigation** - Smooth scrolling to sections
- ✅ **Code Copy Buttons** - One-click copy for code blocks
- ✅ **SEO Optimized** - Meta tags for social sharing
- ✅ **Fast Loading** - Optimized CSS and minimal dependencies
- ✅ **Accessibility** - Semantic HTML, proper contrast ratios

---

## 🚀 Your Site URL

Once GitHub Pages is enabled, your site will be live at:

```
https://tiidee-git.github.io/Rate-Analysis-for-Bhutan/
```

### Custom Domain (Optional)

To use a custom domain (e.g., `rateanaly sis.com`):

1. Go to **Settings → Pages**
2. Enter your custom domain under **Custom domain**
3. Update your domain's DNS records to point to GitHub Pages
4. See [GitHub docs](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site) for details

---

## ✏️ Customizing Your Landing Page

### Edit the Main Page
- **File:** `docs/index.html`
- **Change:** Logo, colors, text, sections
- **Styling:** Modify `docs/styles.css`
- **Features:** Update with `docs/script.js`

### Common Customizations

**Change brand color:**
```css
/* In styles.css, modify :root */
--primary-color: #your-color;
--secondary-color: #your-color;
```

**Update hero text:**
```html
<!-- In index.html, find the hero section -->
<h1>Your Title Here</h1>
<p class="subtitle">Your subtitle</p>
```

**Add team members:**
```html
<!-- Add a team section in index.html -->
<div class="team-grid">
  <!-- Team member cards -->
</div>
```

---

## 🔍 Checking Page Status

### View Deployment Status
- Go to: https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/settings/pages
- Look for the deployment indicator
- Check **Deployments** tab for history

### View Live Site
- Visit: https://tiidee-git.github.io/Rate-Analysis-for-Bhutan/
- Or click the link in the Pages settings

### Debug Issues

If site doesn't appear:
1. Verify `/docs` folder exists with `index.html`
2. Check GitHub Pages settings (source = main branch, /docs folder)
3. Wait 1-2 minutes for GitHub to build
4. Check your GitHub Actions for build logs

---

## 📊 Analytics Integration

To track visitors and engagement:

### Add Google Analytics
```html
<!-- Add to index.html <head> -->
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_ID');
</script>
```

### Add Plausible Analytics (Privacy-Focused)
```html
<!-- Add to index.html <head> -->
<script defer data-domain="yourdomain.com" 
        src="https://plausible.io/js/script.js"></script>
```

---

## 🎨 Design Tips

### Color Scheme
- **Primary:** `#0066cc` (Blue)
- **Secondary:** `#00b4d8` (Cyan)
- **Accent:** `#f77f00` (Orange)

### Layout Best Practices
- Keep hero section simple and focused
- Use whitespace generously
- Maintain consistent spacing between sections
- Use high-quality icons and illustrations

### Content Tips
- Keep it concise - users scan, don't read
- Use bullet points for features
- Include testimonials or success metrics
- Add clear call-to-action buttons
- Link to GitHub, documentation, and support

---

## 🌍 Share Your Landing Page

Once live, share it on:

1. **GitHub Profile** - Add link to bio
2. **Social Media** - Twitter, LinkedIn, Reddit
3. **Dev Communities** - Dev.to, Hacker News, ProductHunt
4. **Awesome Lists** - Add to relevant awesome-* repos
5. **Email** - Share with colleagues and potential users

**Share Links:**
- Repository: https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan
- Landing Page: https://tiidee-git.github.io/Rate-Analysis-for-Bhutan/
- Raw Files: `/docs/` folder

---

## 🚨 Troubleshooting

### "Site not found" error
- ✅ Confirm Pages is enabled in settings
- ✅ Verify source is set to `main` branch, `/docs` folder
- ✅ Check `index.html` exists in `/docs` directory
- ✅ Wait 2-3 minutes for GitHub to build

### Styles not loading
- ✅ Verify `styles.css` path in HTML: `href="styles.css"`
- ✅ Check file is in `/docs/` directory (not subdirectory)
- ✅ Clear browser cache (Ctrl+Shift+Delete or Cmd+Shift+Delete)
- ✅ Check browser console for 404 errors

### Links don't work
- ✅ Internal links should use relative paths: `#features`
- ✅ External links should have `target="_blank"`
- ✅ Verify GitHub URLs are correct

### Custom domain not working
- ✅ Check DNS records are configured correctly
- ✅ CNAME should point to `tiidee-git.github.io`
- ✅ Allow 24 hours for DNS propagation
- ✅ Enable "Enforce HTTPS" in Pages settings

---

## 📞 Support

- **GitHub Pages Docs:** https://docs.github.com/en/pages
- **Troubleshooting:** https://docs.github.com/en/pages/getting-started-with-github-pages/troubleshooting-github-pages-build-errors
- **Report Issues:** https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/issues

---

## ✅ Checklist

- [ ] Enabled GitHub Pages in Settings
- [ ] Set source to: `main` branch, `/docs` folder
- [ ] Verified landing page is live
- [ ] Tested all links and buttons
- [ ] Customized colors/branding (optional)
- [ ] Added Google Analytics (optional)
- [ ] Shared landing page URL on social media
- [ ] Updated GitHub profile with link

---

**Your landing page is ready to impress!** 🎉

Made for Bhutan's Construction Industry with ❤️
