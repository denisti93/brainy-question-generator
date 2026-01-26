CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- (opcional por enquanto; a gente vai usar pgvector no Step 2 do RAG)
-- Se você já tiver instalado a extensão no seu Postgres, isso funciona.
CREATE EXTENSION IF NOT EXISTS vector;