#!/bin/bash
set -e

echo "What do you want to deploy?"
echo "  1) Full Stack (Backend + Frontend)"
echo "  2) Backend only"
echo "  3) Frontend only"
read -p "Choose [1-3]: " choice

case $choice in
  1)
    echo ""
    echo "Deploying backend..."
    cd backend && ./deploy.sh
    
    echo ""
    echo "Deploying frontend..."
    cd ../frontend && ./deploy.sh
    ;;
    
  2)
    echo ""
    cd backend && ./deploy.sh
    ;;
    
  3)
    echo ""
    cd frontend && ./deploy.sh
    ;;
    
  *)
    echo "Invalid choice"
    exit 1
    ;;
esac

echo ""
echo "✅ Done!"
