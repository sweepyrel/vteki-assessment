from classification import classify_request

test_cases = [
    ("Ada tagihan vendor yang perlu diselesaikan.", "invoice"),
    ("Bisa bantu urus pembayaran ini?", "invoice"),
    ("Dana untuk supplier belum ditransfer.", "invoice"),
    ("Perusahaan perlu melunasi kewajiban pembayaran.", "invoice"),
    ("We have an outstanding payment to settle.", "invoice"),
    ("Could you arrange the funds transfer?", "invoice"),
    ("The supplier is waiting for payment.", "invoice"),

    ("Saya tidak bisa membuka aplikasi kantor.", "system_access"),
    ("Akun saya belum bisa digunakan.", "system_access"),
    ("Saya perlu masuk ke sistem operasional.", "system_access"),
    ("Tolong berikan izin untuk melihat data.", "system_access"),
    ("I can't access the internal platform.", "system_access"),
    ("My account needs additional privileges.", "system_access"),
    ("I need access to the company's resources.", "system_access"),

    ("Ada urusan keluarga yang harus saya selesaikan sehingga tidak bisa masuk kerja.", "leave"),
    ("Saya tidak bisa hadir beberapa hari.", "leave"),
    ("Perlu waktu untuk keperluan pribadi dan izin tidak masuk.", "leave"),
    ("Kondisi saya kurang memungkinkan untuk bekerja.", "ambiguous"),
    ("I won't be available for a few days.", "leave"),
    ("I need some personal time off.", "leave"),
    ("I need a few days away from work.", "leave"),

    ("Perangkat kerja saya sudah tidak berfungsi.", "equipment"),
    ("Saya membutuhkan fasilitas tambahan.", "ambiguous"),
    ("Meja kerja saya perlu dilengkapi monitor.", "equipment"),
    ("Ada kebutuhan perangkat untuk proyek baru.", "equipment"),
    ("My current workstation is no longer sufficient.", "equipment"),
    ("I need additional resources for my work.", "equipment"),
    ("The equipment assigned to me is damaged.", "equipment"),

    ("Saya ingin sesuatu untuk pekerjaan.", "ambiguous"),
    ("Ada urusan keluarga yang mendesak.", "ambiguous"),
    ("Saya ingin membicarakan pekerjaan.", "ambiguous"),
    ("Everything is fine.", "ambiguous"),
    ("", "ambiguous"),
]

passed = 0

for index, (text, expected) in enumerate(test_cases, start=1):
    actual = classify_request(text)["category"]
    status = "PASS" if actual == expected else "FAIL"

    if status == "PASS":
        passed += 1

    print(f"{status} | {index:02d} | expected={expected} | actual={actual} | {text}")

print(f"\nRESULT: {passed}/{len(test_cases)} passed")
