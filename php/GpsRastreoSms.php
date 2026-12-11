<?php
/**
 * Cliente PHP para la pasarela GPSRastreo SMS (versión normal y Pro).
 *
 * Uso:
 *   require 'GpsRastreoSms.php';
 *   $sms = new GpsRastreoSms('http://192.168.1.50:8082', 'TU-CLAVE-DEL-SITIO');
 *   $r = $sms->enviar('+527220000000', 'Tu pedido 4521 llega hoy.');
 *   if (!$r['ok']) echo $r['error'];
 *
 * Requiere PHP 7.4+. Usa la extensión curl si está activada; si no, funciona igual sin ella.
 */
class GpsRastreoSms
{
    private string $url;
    private string $clave;
    private int $timeout;

    public function __construct(string $url, string $clave, int $timeout = 15)
    {
        $this->url = rtrim($url, '/') . '/';
        $this->clave = $clave;
        $this->timeout = $timeout;
    }

    /**
     * Pone un SMS en la cola del teléfono.
     *
     * @param string      $para     Número de destino.
     * @param string      $mensaje  Texto del SMS.
     * @param array       $opciones Opcional: ['ai' => true, 'context' => '...', 'prompt' => '...', 'slot' => 0]
     * @return array ['ok' => bool, 'codigo' => int, 'error' => ?string]
     */
    public function enviar(string $para, string $mensaje, array $opciones = []): array
    {
        $datos = array_merge(['to' => $para, 'message' => $mensaje], $opciones);
        $json = json_encode($datos, JSON_UNESCAPED_UNICODE);
        $cabeceras = ['Content-Type: application/json', 'Authorization: ' . $this->clave];

        // Usa curl si está disponible; si no, las funciones de flujo que trae PHP de serie
        [$codigo, $cuerpo, $errorRed] = function_exists('curl_init')
            ? $this->postCurl($json, $cabeceras)
            : $this->postStream($json, $cabeceras);

        if ($cuerpo === false || $codigo === 0) {
            return ['ok' => false, 'codigo' => 0, 'error' => 'Sin conexión con el teléfono: ' . $errorRed];
        }
        if ($codigo === 200) {
            return ['ok' => true, 'codigo' => 200, 'error' => null];
        }
        $mensajes = [
            400 => 'Datos incorrectos',
            401 => 'Clave del sitio no válida o desactivada',
            429 => 'Límite alcanzado o cola llena',
        ];
        $detalle = trim((string) $cuerpo);
        return [
            'ok' => false,
            'codigo' => $codigo,
            'error' => ($mensajes[$codigo] ?? "Error HTTP $codigo") . ($detalle !== '' ? ": $detalle" : ''),
        ];
    }

    private function postCurl(string $json, array $cabeceras): array
    {
        $ch = curl_init($this->url);
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => $this->timeout,
            CURLOPT_HTTPHEADER => $cabeceras,
            CURLOPT_POSTFIELDS => $json,
        ]);
        $cuerpo = curl_exec($ch);
        $codigo = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $error = curl_error($ch);
        curl_close($ch);
        return [$codigo, $cuerpo, $error];
    }

    private function postStream(string $json, array $cabeceras): array
    {
        $contexto = stream_context_create(['http' => [
            'method' => 'POST',
            'header' => implode("\r\n", $cabeceras),
            'content' => $json,
            'timeout' => $this->timeout,
            'ignore_errors' => true, // para leer también las respuestas 4xx
        ]]);
        $cuerpo = @file_get_contents($this->url, false, $contexto);
        $codigo = 0;
        // PHP 8.4+ usa http_get_last_response_headers(); antes, $http_response_header
        $respuesta = function_exists('http_get_last_response_headers')
            ? http_get_last_response_headers()
            : ($http_response_header ?? null);
        if (!empty($respuesta[0]) && preg_match('#HTTP/\S+\s+(\d{3})#', $respuesta[0], $m)) {
            $codigo = (int) $m[1];
        }
        $error = $cuerpo === false ? (error_get_last()['message'] ?? 'error de red') : '';
        return [$codigo, $cuerpo, $error];
    }
}
