import os

root_dir = os.getcwd()
client_dir = os.path.join(root_dir, "client")

gitignore_content = """
# Dependencies
node_modules/
.pnp
.pnp.js

# Environment variables
.env
.env.local
.env.development.local
.env.test.local
.env.production.local

# Build outputs
dist/
build/
.next/
out/

# Logs
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Misc
.DS_Store
*.pem
"""

def create_gitignore():
    # สร้าง .gitignore ที่ Root (Backend)
    with open(os.path.join(root_dir, ".gitignore"), "w") as f:
        f.write(gitignore_content)
    print("✅ Created .gitignore for Backend")

    # สร้าง .gitignore ที่ Client (Frontend)
    with open(os.path.join(client_dir, ".gitignore"), "w") as f:
        f.write(gitignore_content)
    print("✅ Created .gitignore for Frontend")

if __name__ == "__main__":
    create_gitignore()