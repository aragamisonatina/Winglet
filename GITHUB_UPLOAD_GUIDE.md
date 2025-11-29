# Upload Winglet to GitHub

## Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `Winglet`
3. Description: `Real-time flight tracking with FlightAware API`
4. Choose: Public or Private
5. **DO NOT** initialize with README (we already have files)
6. Click "Create repository"

## Step 2: Upload Using Git (Recommended)

Open PowerShell in the Winglet directory and run:

```powershell
# Initialize git repository
git init

# Add all files
git add .

# Create first commit
git commit -m "Initial commit: Winglet flight tracking application"

# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/Winglet.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Alternative: Using GitHub Desktop

1. Download GitHub Desktop from https://desktop.github.com/
2. Open GitHub Desktop
3. File → Add Local Repository
4. Choose the Winglet folder
5. Click "Publish repository"
6. Choose name and description
7. Click "Publish Repository"

## Step 3: Verify Upload

Visit: `https://github.com/YOUR_USERNAME/Winglet`

You should see all your files!

## Step 4: Update README on GitHub

After upload, rename README_GITHUB.md to README.md:

```powershell
# In your local folder
del README.md
ren README_GITHUB.md README.md

# Commit and push
git add README.md
git commit -m "Update README for GitHub"
git push
```

## Files That Will Be Uploaded

✅ Source code:
- main.py
- api_client.py
- flight_tracker.py
- notifications.py
- windows_notifications.py
- config.py
- models.py
- examples.py
- verify_install.py
- __init__.py

✅ Configuration:
- .env.example (template)
- .gitignore (protects your API key)
- requirements.txt

✅ Documentation:
- README_GITHUB.md (main readme)
- QUICKSTART.md
- ILP_DESIGN.md
- PROJECT_STRUCTURE.md
- LICENSE

❌ NOT uploaded (protected by .gitignore):
- .env (your API key stays private!)
- __pycache__/
- *.log files

## Troubleshooting

### "git is not recognized"

Install Git from: https://git-scm.com/download/win

### Authentication Issues

GitHub requires a Personal Access Token:

1. Go to: https://github.com/settings/tokens
2. Generate new token (classic)
3. Select scopes: `repo` (all)
4. Copy the token
5. Use token as password when pushing

Or use GitHub CLI:
```powershell
# Install GitHub CLI
winget install GitHub.cli

# Authenticate
gh auth login

# Push repository
gh repo create Winglet --source=. --public --push
```

## Quick Upload (No Git)

If you don't want to use Git:

1. Create repository on GitHub
2. Click "uploading an existing file"
3. Drag and drop all files EXCEPT .env
4. Add commit message
5. Click "Commit changes"

**Note**: This method loses version history.

## After Upload

Add these to your GitHub repository:

1. **Topics/Tags**: Add topics like `python`, `flight-tracking`, `api`, `ilp`
2. **Description**: "Real-time flight tracking with FlightAware API"
3. **Website**: Add your demo URL if you deploy it

## Share Your Repository

Your repository URL will be:
```
https://github.com/YOUR_USERNAME/Winglet
```

Share it with:
- Professors/TAs for ILP coursework
- Future employers in your portfolio
- Other students (if allowed)

## Next Steps

Consider adding:
- GitHub Actions for automated testing
- More examples and screenshots
- Contributing guidelines
- Issue templates
