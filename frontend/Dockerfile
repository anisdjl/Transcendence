FROM node:22-alpine

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

EXPOSE 5173
CMD ["sh", "-c", "npm run build && npx vite preview --host 0.0.0.0 --port 5173"]
