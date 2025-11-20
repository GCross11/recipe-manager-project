# Frontend Dockerfile for Next.js with hot-reload
FROM node:24-alpine

# Set working directory
WORKDIR /app

# Install dependencies for health checks
RUN apk add --no-cache curl

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy application code
COPY . .

# Expose port
EXPOSE 3000

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:3000 || exit 1

# Run development server with hot-reload
CMD ["npm", "run", "dev"]
