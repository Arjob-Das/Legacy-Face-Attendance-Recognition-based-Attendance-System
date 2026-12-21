<?php
$python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
$command_exec = escapeshellarg($python_bin) . ' ' . escapeshellarg(__DIR__ . '/teach_face.py');
$output = [];
$exit_code = 0;
exec($command_exec, $output, $exit_code);
$trimmed = trim(implode("\n", $output));

echo "<link rel='stylesheet' href='style3.css'>";
echo "<center>";
echo "<h1> Attendance </h1>";

if ($exit_code !== 0 || $trimmed === '') {
    echo "<p>Unable to verify face for attendance.</p>";
} else {
    echo "<script>alert('Attendance Updated Successfully')</script>";
    echo "Updated Attendance : " . htmlspecialchars($trimmed, ENT_QUOTES, 'UTF-8');
}

echo "<br><br>";
echo "<a href='teacher_login.php' class='my-btn' rel='noopener noreferrer'>Back to Login</a>";
echo "</center>";
exit();
?>
