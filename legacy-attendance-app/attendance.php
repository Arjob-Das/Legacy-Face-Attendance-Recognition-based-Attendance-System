<?php
$python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
$command_exec = escapeshellarg($python_bin) . ' ' . escapeshellarg(__DIR__ . '/test.py');
$str_output = shell_exec($command_exec);

if ($str_output === null) {
    echo "Unable to run attendance script.";
} else {
    echo "Attendance Updated Successfully";
}
?>
