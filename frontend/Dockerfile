FROM node:20-slim
WORKDIR /app
ENV NODE_ENV=development
ENV PATH=/app/node_modules/.bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
COPY package.json package-lock.json* ./
RUN npm install --include=dev
COPY . .
RUN npm run build
EXPOSE 5173
CMD ["npx", "vite", "preview", "--host", "0.0.0.0"]
