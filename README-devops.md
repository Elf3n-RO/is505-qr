# Guía de entrega DevOps - Pase

## Evidencia local

1. Copiar `.env.example` a `.env.local` y completar `SUPABASE_URL` y `SUPABASE_PUBLISHABLE_KEY` con datos ficticios.
2. Ejecutar `npm ci`, `npm test`, `npm run build` y `npm start`.
3. Abrir `http://127.0.0.1:3000`, crear un evento, emitir una entrada y validar el mismo código dos veces. La segunda vez debe ser rechazada.
4. En Supabase ejecutar `supabase/migrations/20261216161000_esquema_qr.sql`. Verificar el evento en `pase.events` y la entrada en `pase.tickets`; la relación es `tickets.eventId = events.id` dentro del mismo `space`.

## Evidencia Docker

```powershell
docker build -t pase-devops .
docker run --name pase-devops -p 3000:3000 --env-file .env.local pase-devops
docker stop pase-devops
docker start pase-devops
```

La persistencia de los datos la proporciona Supabase; por eso el dato debe seguir visible después de reiniciar el contenedor.

## CI/CD

El workflow `.github/workflows/ci-cd.yml` ejecuta pruebas, compilación y construcción de imagen en cada push/PR. Solo el job `deploy`, condicionado a `main` y dependiente de `verify`, publica en Vercel.

En GitHub configurar los secretos `VERCEL_TOKEN`, `VERCEL_ORG_ID` y `VERCEL_PROJECT_ID`. En Vercel configurar `SUPABASE_URL` y `SUPABASE_PUBLISHABLE_KEY` como variables de producción. No guardar valores reales en Git.

Para la demostración, usar `examen` como rama productiva, hacer commit de esta mejora, ejecutar `git push origin examen` y seguir la ejecución de Actions hasta la URL pública. En Vercel seleccionar `examen` como Production Branch.
