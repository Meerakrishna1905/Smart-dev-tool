FROM node:20-alpine

WORKDIR /app

# Copy dependency configuration files
COPY package.json ./

# Install packages
RUN npm install

# Copy source code
COPY . .

EXPOSE 3000

# Start Vite dev server on port 3000
CMD ["npm", "run", "dev"]
