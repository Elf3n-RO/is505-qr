# QR Local

Generador de códigos QR en el navegador. La prueba genera matrices y verifica su estructura y la influencia del contenido.

Demostración educativa de integración continua y despliegue continuo. Se conserva la licencia [MIT](LICENSE) del [proyecto original KrisOsoM/qr-local](https://github.com/KrisOsoM/qr-local/tree/ddec435ae6b9df6e442a7579186bb651984e9406). Los componentes integrados se detallan en [los avisos de terceros](THIRD_PARTY_NOTICES.md).

## Verificación

Node.js 24 y npm. Las pruebas se ejecutan con `npm test` después de `npm ci --ignore-scripts`. La compilación con `npm run build` genera la carpeta `dist`. El contenedor de varias etapas sirve únicamente la salida estática.

GitHub Actions valida cada cambio de la rama `main` y las solicitudes de incorporación. La configuración de Vercel vuelve a ejecutar las pruebas en la compilación de producción. Si falla una prueba, no se publica esa versión.
