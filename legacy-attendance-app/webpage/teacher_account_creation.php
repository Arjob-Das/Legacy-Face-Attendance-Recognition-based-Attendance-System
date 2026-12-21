<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Teacher Register</title>
    <link rel="stylesheet" href="style2.css">
</head>

<body>
    <div class="outerbox">
        <div class="innerbox">
            <header class="te-header">
                <h1>Teachers' Registration Form</h1>
            </header>
            <main class="te-body">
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
                        <label for="teachid">ID:</label>
                        <input type="text" id="teachid" name="teachid" pattern="[A-Za-z0-9_-]+" required>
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
                        <label for="dept">Department :</label>
                        <input type="text" id="dept" name="dept" required>
                    </p>
                    <p>
                        <label for="assigned_class">Assigned Class:</label>
                        <input type="text" id="assigned_class" name="assigned_class" required>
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
                        *Image File Must be in jpeg/png format
                    </p>
                    <p>
                        <input type="submit" id="submit" value="SUBMIT">
                    </p>
                </form>
            </main>
        </div>
        <div class="square c1"></div>
        <div class="square c2"></div>
    </div>
</body>

</html>
<?php
if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $id = trim($_POST["teachid"] ?? '');
    $fname = trim($_POST["fname"] ?? '');
    $lname = trim($_POST["lname"] ?? '');
    $cyr = intval($_POST["cyr"] ?? 0);
    $styr = intval($_POST["styr"] ?? 0);
    $dept = trim($_POST["dept"] ?? '');
    $assigned_class = trim($_POST["assigned_class"] ?? '');
    $tad = intval($_POST["tad"] ?? 0);

    if (!preg_match('/^[A-Za-z0-9_-]+$/', $id)) {
        exit('<script>alert("Invalid Teacher ID. Use only letters, numbers, underscores, or hyphens.")</script>');
    }

    if (!isset($_FILES["fileToUpload"]) || $_FILES["fileToUpload"]["error"] !== UPLOAD_ERR_OK) {
        exit('<script>alert("Sorry, please select a valid image file to upload.")</script>');
    }

    $ext = strtolower(pathinfo($_FILES["fileToUpload"]["name"], PATHINFO_EXTENSION));
    $allowed_exts = ['jpg', 'jpeg', 'png'];
    if (!in_array($ext, $allowed_exts, true) || @getimagesize($_FILES["fileToUpload"]["tmp_name"]) === false) {
        exit('<script>alert("Sorry, your file was not uploaded due to type mismatch.")</script>');
    }

    $target_dir = __DIR__ . "/ImagesT/";
    if (!is_dir($target_dir)) {
        mkdir($target_dir, 0755, true);
    }

    $destination = $target_dir . $id . ".jpg";
    if (!move_uploaded_file($_FILES["fileToUpload"]["tmp_name"], $destination)) {
        exit('<script>alert("Sorry, there was an error uploading your file.")</script>');
    }

    echo '<script>alert("The file has been uploaded.")</script>';

    $python_bin = getenv('PYTHON_BIN') ?: (PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');

    $command_exec = escapeshellarg($python_bin) . " " . escapeshellarg(__DIR__ . "/image_uploader_T.py");
    $upload_output = [];
    $upload_exit = 0;
    exec($command_exec, $upload_output, $upload_exit);
    if ($upload_exit !== 0) {
        exit('<script>alert("Failed to encode and upload teacher image. Check server logs.")</script>');
    }

    $command_exec = escapeshellarg($python_bin) . " " .
                    escapeshellarg(__DIR__ . "/adddatateacher.py") . " " .
                    escapeshellarg($fname) . " " .
                    escapeshellarg($lname) . " " .
                    escapeshellarg($id) . " " .
                    escapeshellarg((string) $cyr) . " " .
                    escapeshellarg((string) $styr) . " " .
                    escapeshellarg($assigned_class) . " " .
                    escapeshellarg((string) $tad) . " " .
                    escapeshellarg($dept);
    $add_output = [];
    $add_exit = 0;
    exec($command_exec, $add_output, $add_exit);
    if ($add_exit !== 0) {
        exit('<script>alert("Image uploaded, but failed to save teacher record. Check server logs.")</script>');
    }
}
?>
