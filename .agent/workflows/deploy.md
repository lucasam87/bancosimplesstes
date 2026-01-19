---
description: Deploy the complete application to Google Cloud Run
---

# Deploy para Google Cloud Run (Back + Front)

Este guia descreve como realizar o deploy do Bankofthe usando o Cloud Run, que hospedará tanto a API FastAPI quanto o frontend React.

### Pré-requisitos
1. **Google Cloud SDK** (gcloud CLI) instalado e autenticado.
2. **Docker** instalado (opcional, se usar o Cloud Build).
3. Ter o ID do seu projeto Google Cloud configurado: `gcloud config set project [PROJECT_ID]`.

### Passo a Passo

#### 1. Preparar o Ambiente
Certifique-se de que o `firebase-key.json` NÃO seja enviado para o repositório público, mas saiba que para o deploy no Cloud Run usaremos Variáveis de Ambiente.

#### 2. Deploy via Cloud Run (Simplificado)
Você pode fazer o deploy diretamente do seu terminal. O gcloud irá enviar o código e construir a imagem usando o Cloud Build.

// turbo
```bash
gcloud run deploy bankofthe \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GEMINI_API_KEY=SUA_API_KEY_AQUI,SECRET_KEY=UMA_CHAVE_ALEATORIA_AQUI"
```

#### 3. Configurar Credenciais do Firebase no Cloud Run
No console do Cloud Run, em **"Edit & Deploy New Revision"**:
1. Vá em **Variables & Secrets**.
2. Adicione a variável `FIREBASE_CREDENTIALS` contendo o JSON completo da sua service account ou o caminho para o arquivo montado como Secret.

#### 4. (Alternativa) Build Manual
Se preferir construir manualmente a imagem:

```bash
docker build -t gcr.io/[PROJECT_ID]/bankofthe .
docker push gcr.io/[PROJECT_ID]/bankofthe
gcloud run deploy bankofthe --image gcr.io/[PROJECT_ID]/bankofthe
```

### Notas Importantes
- O backend está configurado para servir o frontend a partir da pasta `/dist`.
- Verifique se o `requirements.txt` contém todas as dependências necessárias.
- O Cloud Run irá expor uma URL (ex: `https://bankofthe-xyz.a.run.app`) que será o ponto de entrada único.

---
**Dica**: Se você for usar apenas o Firebase Hosting para o frontend, lembre-se de configurar a `URL` da API no frontend para apontar para o Cloud Run.
