<?php
/**
 * Página de ejemplo: formulario para enviar un SMS desde tu sitio web.
 * Copia esta carpeta a tu servidor, edita config.php y abre enviar.php.
 *
 * IMPORTANTE: protege esta página (login, .htaccess...) para que nadie más envíe SMS.
 */
require __DIR__ . '/GpsRastreoSms.php';
$config = require __DIR__ . '/config.php';

$resultado = null;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $sms = new GpsRastreoSms($config['url'], $config['clave']);
    $opciones = [];
    if (!empty($_POST['ai'])) {
        $opciones['ai'] = true;
    }
    if (!empty($_POST['contexto'])) {
        $opciones['context'] = $_POST['contexto'];
    }
    $resultado = $sms->enviar(trim($_POST['para'] ?? ''), trim($_POST['mensaje'] ?? ''), $opciones);
}
$h = fn($s) => htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
?>
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Enviar SMS · GPSRastreo</title>
    <style>
        body { font-family: system-ui, sans-serif; max-width: 520px; margin: 40px auto; padding: 0 16px; }
        label { display: block; margin-top: 14px; font-weight: 600; }
        input[type=text], textarea { width: 100%; padding: 8px; box-sizing: border-box; }
        button { margin-top: 18px; padding: 10px 18px; }
        .ok { color: #1a7f37; } .error { color: #c62828; }
    </style>
</head>
<body>
<h1>Enviar SMS</h1>
<?php if ($resultado): ?>
    <p class="<?= $resultado['ok'] ? 'ok' : 'error' ?>">
        <?= $resultado['ok'] ? 'SMS en cola. El teléfono lo enviará en breve.' : $h($resultado['error']) ?>
    </p>
<?php endif; ?>
<form method="post">
    <label>Número <input type="text" name="para" required placeholder="+527220000000"></label>
    <label>Mensaje <textarea name="mensaje" rows="4" required></textarea></label>
    <label><input type="checkbox" name="ai" value="1"> Personalizar con IA</label>
    <label>Datos del cliente para la IA (solo Pro) <input type="text" name="contexto" placeholder="Ana, cliente desde 2023"></label>
    <button type="submit">Enviar</button>
</form>
</body>
</html>
