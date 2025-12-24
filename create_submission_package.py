"""
Prepare Submission Package
Creates a clean ZIP file ready for submission (excludes .env, cache, etc.)
"""
import shutil
import os
from pathlib import Path
import zipfile
from datetime import datetime

# Color codes
GREEN = '\033[92m'
BLUE = '\033[94m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def print_success(text):
    print(f"{GREEN}✅ {text}{RESET}")

def print_info(text):
    print(f"{BLUE}ℹ️  {text}{RESET}")

def print_warning(text):
    print(f"{YELLOW}⚠️  {text}{RESET}")

# Directories and files to exclude
EXCLUDE_PATTERNS = {
    # Environment and virtual env
    '.env',
    '.venv',
    'venv',
    'env',
    'ENV',
    
    # Python cache
    '__pycache__',
    '*.pyc',
    '*.pyo',
    '*.pyd',
    '.Python',
    
    # IDE
    '.vscode',
    '.idea',
    '*.swp',
    '*.swo',
    
    # OS
    '.DS_Store',
    'Thumbs.db',
    
    # Data files (will be regenerated)
    'data/uploads',
    'data/faiss_index',
    'logs',
    
    # Build artifacts
    'build',
    'dist',
    '*.egg-info',
    
    # Submission package itself
    'submission',
    '*.zip',
}

def should_exclude(path, exclude_patterns):
    """Check if path should be excluded."""
    path_str = str(path)
    
    # Check exact matches
    if path.name in exclude_patterns:
        return True
    
    # Check if any parent directory matches
    for parent in path.parents:
        if parent.name in exclude_patterns:
            return True
    
    # Check wildcard patterns
    for pattern in exclude_patterns:
        if '*' in pattern:
            ext = pattern.replace('*', '')
            if path_str.endswith(ext):
                return True
    
    return False

def create_submission_package():
    """Create a clean submission package."""
    print_info("Creating submission package...")
    
    # Create timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Submission directory and ZIP file
    submission_dir = Path("submission_package")
    project_name = "smart_rag_api"
    zip_filename = f"{project_name}_submission_{timestamp}.zip"
    
    # Clean up old submission directory if exists
    if submission_dir.exists():
        print_info(f"Removing old submission directory...")
        shutil.rmtree(submission_dir)
    
    # Create fresh submission directory
    submission_dir.mkdir()
    project_dir = submission_dir / project_name
    project_dir.mkdir()
    
    print_success(f"Created directory: {project_dir}")
    
    # Copy files
    print_info("Copying files...")
    
    copied_files = 0
    skipped_files = 0
    
    for item in Path(".").rglob("*"):
        # Skip if it's a directory
        if item.is_dir():
            continue
        
        # Skip if in exclude list
        if should_exclude(item, EXCLUDE_PATTERNS):
            skipped_files += 1
            continue
        
        # Skip if in submission directory
        if "submission" in str(item):
            continue
        
        # Create destination path
        rel_path = item.relative_to(".")
        dest_path = project_dir / rel_path
        
        # Create parent directories
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Copy file
        try:
            shutil.copy2(item, dest_path)
            copied_files += 1
        except Exception as e:
            print_warning(f"Failed to copy {item}: {e}")
    
    print_success(f"Copied {copied_files} files")
    print_info(f"Skipped {skipped_files} files/directories")
    
    # Verify critical files exist
    print_info("Verifying critical files...")
    
    critical_files = [
        "README.md",
        "requirements.txt",
        ".env.example",
        "main.py",
        "app_ui.py",
        "quick_start.py",
        "Dockerfile",
        "docker-compose.yml",
    ]
    
    all_present = True
    for filename in critical_files:
        if (project_dir / filename).exists():
            print_success(f"Found: {filename}")
        else:
            print_warning(f"Missing: {filename}")
            all_present = False
    
    # Check that .env is NOT included
    if (project_dir / ".env").exists():
        print_warning("WARNING: .env file found in package! Removing for security...")
        (project_dir / ".env").unlink()
    else:
        print_success(".env file correctly excluded")
    
    # Create ZIP file
    print_info(f"Creating ZIP file: {zip_filename}")
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in project_dir.rglob("*"):
            if file.is_file():
                arcname = file.relative_to(submission_dir)
                zipf.write(file, arcname)
    
    # Get ZIP size
    zip_size_mb = Path(zip_filename).stat().st_size / (1024 * 1024)
    
    print_success(f"Created ZIP file: {zip_filename}")
    print_info(f"ZIP size: {zip_size_mb:.2f} MB")
    
    # Clean up submission directory
    shutil.rmtree(submission_dir)
    
    return zip_filename, all_present, copied_files

def main():
    """Main function."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{'SUBMISSION PACKAGE CREATOR':^60}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    # Check if .env exists
    if Path(".env").exists():
        with open(".env", "r") as f:
            env_content = f.read()
        
        if "your_openai_api_key_here" in env_content:
            print_warning(".env file has placeholder API key")
            print_warning("Remember to configure it before testing!")
        else:
            print_success(".env file is configured (will be excluded from package)")
    else:
        print_warning(".env file not found")
        print_info("Create it from .env.example before testing")
    
    # Create package
    try:
        zip_filename, all_present, file_count = create_submission_package()
        
        print(f"\n{BLUE}{'='*60}{RESET}")
        print(f"{GREEN}{'SUBMISSION PACKAGE CREATED':^60}{RESET}")
        print(f"{BLUE}{'='*60}{RESET}\n")
        
        if all_present:
            print_success("All critical files included")
        else:
            print_warning("Some critical files might be missing")
        
        print()
        print_info(f"Package name: {zip_filename}")
        print_info(f"Files included: {file_count}")
        print()
        print_info("Next steps:")
        print("  1. Extract the ZIP to test it")
        print("  2. Follow instructions in README.md")
        print("  3. Test with: python quick_start.py")
        print("  4. Submit the ZIP file or upload to GitHub")
        print()
        
        # Create submission notes
        notes_file = "SUBMISSION_NOTES.txt"
        with open(notes_file, "w") as f:
            f.write("SUBMISSION PACKAGE NOTES\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Package: {zip_filename}\n")
            f.write(f"Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Files: {file_count}\n\n")
            f.write("IMPORTANT:\n")
            f.write("- .env file is NOT included (contains API key)\n")
            f.write("- Evaluator must create .env from .env.example\n")
            f.write("- Evaluator must add their OPENAI_API_KEY\n\n")
            f.write("TESTING INSTRUCTIONS:\n")
            f.write("1. Extract ZIP file\n")
            f.write("2. Copy .env.example to .env\n")
            f.write("3. Add OpenAI API key to .env\n")
            f.write("4. pip install -r requirements.txt\n")
            f.write("5. python quick_start.py\n\n")
            f.write("See README.md for complete setup instructions.\n")
        
        print_success(f"Created submission notes: {notes_file}")
        
    except Exception as e:
        print_warning(f"Error creating package: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
