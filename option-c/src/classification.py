import re


CATEGORY_PATTERNS = {
    "invoice": [
        # Invoice and billing
        r"\binvoices?\b",
        r"\bbills?\b",
        r"\bfaktur\b",
        r"\btagihan\b",
        r"\bbiaya vendor\b",
        r"\boutstanding payment\b",
        r"\bunpaid balance\b",

        # Payment requests
        r"\bpay(?:ment|ing)?\b",
        r"\bbayar\b",
        r"\bpembayaran\b",
        r"\bpelunasan\b",
        r"\bmelunasi\b",
        r"\bmentransfer\b",
        r"\btransfer dana\b",
        r"\bdana untuk supplier\b",
        r"\bsupplier belum ditransfer\b",
        r"\bfunds transfer\b",
        r"\bproses pembayaran\b",
        r"\bselesaikan pembayaran\b",
        r"\bmemproses tagihan\b",
        r"\bmelakukan pembayaran\b",
        r"\bsettle the payment\b",
        r"\bprocess the payment\b",
        r"\bmake a payment\b",
        r"\barrange the payment\b",
        r"\barrange the funds transfer\b",
        r"\btransfer the funds\b",
        r"\bsupplier is waiting for payment\b",
        r"\bvendor is waiting for payment\b",
    ],

    "system_access": [
        # Access and permissions
        r"\baccess\b",
        r"\bpermission\b",
        r"\bprivileges?\b",
        r"\bauthori[sz]ation\b",
        r"\bcredentials\b",
        r"\bhak akses\b",
        r"\bizin akses\b",
        r"\bakses\b",
        r"\bperizinan sistem\b",
        r"\bhak administrator\b",
        r"\bakses administrator\b",
        r"\bakses database\b",
        r"\bakses sistem\b",
        r"\bakses aplikasi\b",
        r"\bizin untuk melihat data\b",
        r"\bizin melihat data\b",
        r"\bpermission to view data\b",
        r"\bpermission to access data\b",

        # Accounts and login problems
        r"\buser account\b",
        r"\baccount access\b",
        r"\bakun pengguna\b",
        r"\bakun saya\b",
        r"\bakun terkunci\b",
        r"\bkata sandi\b",
        r"\bpassword\b",
        r"\blog ?in\b",
        r"\bsign ?in\b",
        r"\bmasuk ke sistem\b",
        r"\bmembuka aplikasi\b",
        r"\btidak bisa membuka aplikasi\b",
        r"\bcannot access\b",
        r"\bcan't access\b",
        r"\bunable to access\b",
        r"\bcan't log in\b",
        r"\bcannot log in\b",
        r"\bgrant me access\b",
        r"\bprovide access\b",
        r"\bunlock my account\b",
    ],

    "leave": [
        # Leave and time off
        r"\bleave\b",
        r"\bannual leave\b",
        r"\bsick leave\b",
        r"\bvocation\b",
        r"\bvacation\b",
        r"\btime off\b",
        r"\bday off\b",
        r"\bpersonal time\b",
        r"\bcuti\b",
        r"\blibur\b",
        r"\bizin tidak masuk\b",
        r"\bizin kerja\b",
        r"\bizin beberapa hari\b",
        r"\bpermohonan izin\b",
        r"\bajukan izin\b",
        r"\bambil cuti\b",
        r"\bmengajukan cuti\b",

        # Absence and availability
        r"\babsen kerja\b",
        r"\btidak masuk kerja\b",
        r"\bnggak masuk kerja\b",
        r"\btidak bisa masuk kerja\b",
        r"\btidak dapat masuk kerja\b",
        r"\bberhalangan masuk\b",
        r"\bberhalangan hadir\b",
        r"\btidak dapat hadir\b",
        r"\btidak bisa hadir\b",
        r"\btidak tersedia\b",
        r"\bperlu istirahat\b",
        r"\bperlu waktu untuk urusan pribadi\b",
        r"\bkeperluan pribadi\b",
        r"\bneed some time off\b",
        r"\bfew days away from work\b",
        r"\bdays away from work\b",
        r"\btime away from work\b",
        r"\bbe away from work\b",
        r"\bnot available for work\b",
        r"\bwon't be available\b",
        r"\bwill not be available\b",
        r"\bunable to attend work\b",
        r"\bcan't come to work\b",
        r"\bcannot come to work\b",
        r"\brequest time off\b",
        r"\btake some time off\b",
    ],

    "equipment": [
        # Equipment and workplace resources
        r"\bequipment\b",
        r"\bdevice\b",
        r"\bdevices\b",
        r"\bhardware\b",
        r"\bworkstation\b",
        r"\bcomputer\b",
        r"\bdesktop\b",
        r"\bnotebook\b",
        r"\blaptop\b",
        r"\bmonitor\b",
        r"\bkeyboard\b",
        r"\bmouse\b",
        r"\bprinter\b",
        r"\bheadset\b",
        r"\bcharger\b",
        r"\bperangkat\b",
        r"\bperalatan\b",
        r"\bperlengkapan kerja\b",
        r"\bfasilitas kerja\b",
        r"\bkomputer\b",
        r"\bmonitor tambahan\b",
        r"\bperangkat baru\b",
        r"\bpengadaan perangkat\b",
        r"\bpenggantian perangkat\b",
        r"\bperangkat pengganti\b",

        # Equipment condition and needs
        r"\brusak\b",
        r"\bkerusakan\b",
        r"\btidak berfungsi\b",
        r"\btidak menyala\b",
        r"\berror\b",
        r"\bmalfunction(?:ing)?\b",
        r"\bbroken\b",
        r"\bdamaged\b",
        r"\bnot working\b",
        r"\bneeds replacing\b",
        r"\bneed a replacement\b",
        r"\breplace my\b",
        r"\badditional equipment\b",
        r"\badditional resources\b",
        r"\bnew equipment\b",
        r"\bnew device\b",
        r"\bwork resources\b",
        r"\bperlu pengganti\b",
        r"\bbutuh pengganti\b",
        r"\bperlu perangkat\b",
        r"\bmembutuhkan perangkat\b",
        r"\bbutuh peralatan\b",
    ],
}


def normalize_text(request_text):
    """Normalize text before checking request intent."""
    if not isinstance(request_text, str):
        return ""

    text = request_text.lower().strip()
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text


def classify_request(request_text):
    """
    Classify employee requests into supported workflow categories.

    This is a deterministic pattern-based classifier, not a
    machine-learning semantic model.
    """
    text = normalize_text(request_text)

    if not text:
        return {
            "category": "ambiguous",
            "confidence": 0.0
        }

    scores = {}

    for category, patterns in CATEGORY_PATTERNS.items():
        scores[category] = sum(
            1 for pattern in patterns
            if re.search(pattern, text)
        )

    matched_categories = [
        category
        for category, score in scores.items()
        if score > 0
    ]

    # Multiple matching categories require human review.
    if len(matched_categories) != 1:
        return {
            "category": "ambiguous",
            "confidence": 0.0
        }

    category = matched_categories[0]
    total_score = sum(scores.values())

    return {
        "category": category,
        "confidence": round(scores[category] / total_score, 2)
    }
