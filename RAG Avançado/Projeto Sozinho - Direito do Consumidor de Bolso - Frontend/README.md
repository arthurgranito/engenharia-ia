# Direito do Consumidor de Bolso — Frontend

Interface de chat para tirar dúvidas sobre o **Código de Defesa do Consumidor (CDC)** e o **Decreto do SAC (Decreto 13.135/2026)**, conectada ao backend RAG existente.

## Stack

- **Vite + React + TypeScript**
- **Tailwind CSS**
- **Framer Motion**
- **react-markdown**

## Como instalar e rodar

1. Instale as dependências:

```bash
npm install
```

2. Inicie o servidor de desenvolvimento:

```bash
npm run dev
```

3. Abra no navegador o endereço exibido no terminal (geralmente `http://localhost:5173`).

## Configurando a URL da API (`VITE_API_URL`)

Por padrão, o frontend envia as requisições para `http://127.0.0.1:8000` (`POST /perguntar`).

Para apontar para outro endereço, crie um arquivo `.env` na raiz desta pasta (você pode copiar o `.env.example`) e defina a variável `VITE_API_URL`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Após alterar o `.env`, reinicie o `npm run dev`.

## Build de produção

```bash
npm run build
npm run preview
```
