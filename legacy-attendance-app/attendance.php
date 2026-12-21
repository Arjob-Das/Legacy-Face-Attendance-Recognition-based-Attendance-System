<?php
$python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
$command_exec = escapeshellarg($python_bin) . ' ' . escapeshellarg(__DIR__ . '/test.py');
$output = [];
$exit_code = 0;
exec($command_exec, $output, $exit_code);

if ($exit_code !== 0) {
    echo "Unable to run attendance script.";
} else {
    echo "Attendance Updated Successfully";
}
?>
