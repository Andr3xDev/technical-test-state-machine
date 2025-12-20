# Use Node.js 20 Alpine image
FROM node:20-alpine

# Install pnpm
RUN npm install -g pnpm

# Set working directory
WORKDIR /app

# Copy package files
COPY package.json pnpm-lock.yaml ./

# Install dependencies
RUN pnpm install

# Copy application code
COPY . .

# Expose Vite default port
EXPOSE 5173

# Command will be overridden by docker-compose
CMD ["pnpm", "dev"]
