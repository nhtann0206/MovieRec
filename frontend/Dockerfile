# Base image
FROM node:18-alpine

# Set working directory
WORKDIR /app

# Install dependencies
COPY package.json package-lock.json ./
RUN npm ci

# Copy source code
COPY . .

# Build for production
# RUN npm run build

# Expose the port
EXPOSE 3000

# Start the app
CMD ["npm", "start"]
