FROM node:22-alpine

WORKDIR /app

COPY package.json ./
COPY bin ./bin
COPY src ./src
COPY skills ./skills
COPY README.md LICENSE ./

USER node

ENTRYPOINT ["node", "/app/bin/xoenglish-mcp.mjs"]
