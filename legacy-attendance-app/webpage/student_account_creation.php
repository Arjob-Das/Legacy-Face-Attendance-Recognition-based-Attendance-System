<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Register</title>
    <link rel="stylesheet" href="style1.css">
</head>

<body>
    <div class="outerbox">
        <div class="innerbox">
            <header class="stu-header">
                <h1>Registration Form</h1>
            </header>
            <main class="stu-body">
                <form method="post" enctype="multipart/form-data" action="<?php echo htmlspecialchars($_SERVER['PHP_SELF'], ENT_QUOTES, 'UTF-8'); ?>">
                    <p>
                        <label for="fname">First Name:</label>
                        <input type="text" id="fname" name="fname" required>
                    </p>
                    <p>
                        <label for="lname">Last Name:</label>
                        <input type="text" id="lname" name="lname" required>
                    </p>
                    <p>
                        <label for="studid">ID:</label>
                        <input type="text" id="studid" name="studid" pattern="[A-Za-z0-9_-]+" required>
                    </p>
                    <p>
                        <label for="cyr">Current Year:</label>
                        <input type="number" id="cyr" name="cyr" required>
                    </p>
                    <p>
                        <label for="styr">Starting Year:</label>
                        <input type="number" id="styr" name="styr" required>
                    </p>
                    <p>
                        <label for="major">Major:</label>
                        <input type="text" id="major" name="major" required>
                    </p>
                    <p>
                        <label for="standing">Standing:</label>
                        <input type="text" id="standing" name="standing" required>
                    </p>
                    <p>
                        <label for="tad">Total Attendance:</label>
                        <input type="number" id="tad" name="tad" required>
                    </p>
                    <p>
                        <label for="fileToUpload">Upload your image:</label>
                        <input type="file" name="fileToUpload" id="fileToUpload" accept="image/jpeg,image/png" required>
                    </p>
                    <p>
                        *Image File must be in jpeg/png format
                    </p>
                    <p>
                        <input type="submit" id="submit" value="SUBMIT">
                    </p>
                </form>
            </main>
        </div>
        <div class="circle c1"></div>
        <div class="circle c2"></div>
    </div>
</body>

</html>
<?php
if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $id = trim($_POST["studid"] ?? '');
    $fname = trim($_POST["fname"] ?? '');
    $lname = trim($_POST["lname"] ?? '');
    $cyr = intval($_POST["cyr"] ?? 0);
    $styr = intval($_POST["styr"] ?? 0);
    $major = trim($_POST["major"] ?? '');
    $standing = trim($_POST["standing"] ?? '');
    $tad = intval($_POST["tad"] ?? 0);

    if (!preg_match('/^[A-Za-z0-9_-]+$/', $id)) {
        exit('<script>alert("Invalid Student ID. Use only letters, numbers, underscores, or hyphens.")</script>');
    }

    if (!isset($_FILES["fileToUpload"]) || $_FILES["fileToUpload"]["error"] !== UPLOAD_ERR_OK) {
        exit('<script>alert("Sorry, please select a valid image file to upload.")</script>');
    }

    $ext = strtolower(pathinfo($_FILES["fileToUpload"]["name"], PATHINFO_EXTENSION));
    $allowed_exts = ['jpg', 'jpeg', 'png'];
    if (!in_array($ext, $allowed_exts, true) || @getimagesize($_FILES["fileToUpload"]["tmp_name"]) === false) {
        exit('<script>alert("Sorry, your file was not uploaded due to type mismatch.")</script>');
    }

    $target_dir = __DIR__ . "/Images/";
    if (!is_dir($target_dir)) {
        mkdir($target_dir, 0755, true);
    }

    $destination = $target_dir . $id . ".jpg";
    if (!move_uploaded_file($_FILES["fileToUpload"]["tmp_name"], $destination)) {
        exit('<script>alert("Sorry, there was an error uploading your file.")</script>');
    }

    echo '<script>alert("The file has been uploaded.")</script>';

    $python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');

    $command_exec = escapeshellarg($python_bin) . " " .
                    escapeshellarg(__DIR__ . "/adddata.py") . " " .
                    escapeshellarg($fname) . " " .
                    escapeshellarg($lname) . " " .
                    escapeshellarg($id) . " " .
                    escapeshellarg((string) $cyr) . " " .
                    escapeshellarg((string) $styr) . " " .
                    escapeshellarg($standing) . " " .
                    escapeshellarg((string) $tad) . " " .
                    escapeshellarg($major);
    $add_output = [];
    $add_exit = 0;
    exec($command_exec, $add_output, $add_exit);
    if ($add_exit !== 0) {
        exit('<script>alert("Failed to save student record. Check server logs.")</script>');
    }

    $command_exec = escapeshellarg($python_bin) . " " . escapeshellarg(__DIR__ . "/image_uploader.py");
    $upload_output = [];
    $upload_exit = 0;
    exec($command_exec, $upload_output, $upload_exit);
    if ($upload_exit !== 0) {
        exit('<script>alert("Student record saved, but face encoding upload failed. Check server logs.")</script>');
    }
}
?>
