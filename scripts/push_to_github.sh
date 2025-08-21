#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root directory
PROJECT_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"

# Change to project root
cd "$PROJECT_ROOT" || { echo -e "${RED}Cannot change to project directory${NC}"; exit 1; }

echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}        GITHUB REPOSITORY SETUP            ${NC}"
echo -e "${BLUE}============================================${NC}"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo -e "${RED}Git is not installed. Please install Git first.${NC}"
    exit 1
fi

# Check if .git directory exists
if [ -d ".git" ]; then
    echo -e "${GREEN}Git repository already initialized${NC}"
else
    echo -e "${YELLOW}Initializing Git repository...${NC}"
    git init
    echo -e "${GREEN}Git repository initialized${NC}"
fi

# Create or update .gitignore if it doesn't exist or is empty
if [ ! -f ".gitignore" ] || [ ! -s ".gitignore" ]; then
    echo -e "${YELLOW}Creating .gitignore file...${NC}"
    cat > .gitignore << 'EOL'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# Node.js / Frontend
node_modules/
npm-debug.log
yarn-debug.log
yarn-error.log
.pnpm-debug.log
.DS_Store
.env.local
.env.development.local
.env.test.local
.env.production.local

# IDE specific files
.idea/
.vscode/
*.swp
*.swo

# Local environment files
.env
.env.local

# Database
*.db
*.sqlite3
*.sql

# Logs
logs/
*.log

# Data directories
data/raw/
data/processed/
backups/

# Cache
cache/
.cache/
EOL
    echo -e "${GREEN}.gitignore file created${NC}"
fi

# Add all files to git
echo -e "${YELLOW}Adding all files to git...${NC}"
git add .

# Create initial commit if no commits exist
COMMIT_COUNT=$(git rev-list --count HEAD 2>/dev/null || echo "0")
if [ "$COMMIT_COUNT" == "0" ]; then
    echo -e "${YELLOW}Creating initial commit...${NC}"
    git commit -m "Initial commit: Movie Recommendation System"
else
    echo -e "${YELLOW}Creating new commit...${NC}"
    echo -e "Enter a commit message (or press Enter for default):"
    read -r COMMIT_MSG
    if [ -z "$COMMIT_MSG" ]; then
        COMMIT_MSG="Update Movie Recommendation System"
    fi
    git commit -m "$COMMIT_MSG"
fi

# GitHub repository setup
echo -e "\n${BLUE}============================================${NC}"
echo -e "${BLUE}      GITHUB REMOTE CONFIGURATION           ${NC}"
echo -e "${BLUE}============================================${NC}"
echo -e "${YELLOW}To push your code to GitHub, you need to:${NC}"
echo -e "1. Create a new GitHub repository at https://github.com/new"
echo -e "2. Enter the repository name and optional description"
echo -e "3. Choose public or private visibility"
echo -e "4. Do NOT initialize with README, .gitignore, or license"
echo -e "5. Click 'Create repository'"
echo -e "\n${YELLOW}Once created, enter the GitHub repository URL:${NC}"
read -r GITHUB_URL

# Extract username and repo name from GitHub URL
if [[ "$GITHUB_URL" =~ github\.com[:/]([^/]+)/([^/]+)(\.git)? ]]; then
    GITHUB_USER="${BASH_REMATCH[1]}"
    GITHUB_REPO="${BASH_REMATCH[2]}"
    
    if [[ "$GITHUB_REPO" == *.git ]]; then
        GITHUB_REPO="${GITHUB_REPO%.git}"
    fi
    
    # Check if remote already exists
    if git remote | grep -q "origin"; then
        echo -e "${YELLOW}Remote 'origin' already exists. Updating URL...${NC}"
        git remote set-url origin "https://github.com/$GITHUB_USER/$GITHUB_REPO.git"
    else
        echo -e "${YELLOW}Adding remote 'origin'...${NC}"
        git remote add origin "https://github.com/$GITHUB_USER/$GITHUB_REPO.git"
    fi
    
    # Push code to GitHub
    echo -e "${YELLOW}Pushing code to GitHub...${NC}"
    git push -u origin main 2>/dev/null || git push -u origin master
    
    echo -e "\n${GREEN}============================================${NC}"
    echo -e "${GREEN}      REPOSITORY PUSHED SUCCESSFULLY!       ${NC}"
    echo -e "${GREEN}============================================${NC}"
    echo -e "Your code is now available at: ${GITHUB_URL}"
else
    echo -e "${RED}Invalid GitHub URL format.${NC}"
    echo -e "${YELLOW}Example URL: https://github.com/username/repository${NC}"
    echo -e "\nYou can manually set the remote with:"
    echo -e "${BLUE}git remote add origin <your-github-url>${NC}"
    echo -e "${BLUE}git push -u origin main${NC}"
fi
