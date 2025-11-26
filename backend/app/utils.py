import re
import logging

logger = logging.getLogger(__name__)


def extract_semester(subject_code):
    match = re.search(r'(\d{3})', subject_code)
    if not match:
        logger.warning(f"Could not extract semester from subject code: {subject_code}")
        return None
    return int(match.group(1)[0])


def extract_result_code(url):
    pattern = r'https://results\.vtu\.ac\.in(/[^/]+)/index\.php'
    match = re.match(pattern, url)
    if not match:
        logger.warning(f"Could not extract result code from URL: {url}")
        return None
    return match.group(1)


def parse_usn(usn):
    match = re.match(r'^([A-Z0-9]{3})(\d{2})([A-Z]+)(\d{3})$', usn)
    if not match:
        logger.warning(f"Invalid USN format: {usn}")
        return None
    data = {
        "college_code": match.group(1),
        "batch": int("20" + match.group(2)),
        "branch": match.group(3),
        "roll_no": match.group(4),
    }
    return data


def validate_scrape_student_request(data):
    errors = []

    if not data.get("usn"): errors.append("USN is required")
    if not data.get("branch"): errors.append("Branch is required")
    if not data.get("semester"): errors.append("semester is required")
    if not data.get("result_link"): errors.append("Result link is required")

    if errors:
        logger.warning(f"Student scrape validation failed: {errors}")
        return False, None, errors

    code = extract_result_code(data.get("result_link"))
    if not code:
        logger.warning(f"Invalid VTU results URL: {data.get('result_link')}")
        return False, None, ["Invalid VTU results URL"]

    parsed = parse_usn(data.get("usn"))
    if not parsed:
        logger.warning(f"Invalid USN format: {data.get('usn')}")
        return False, None, ["Invalid USN format"]

    if parsed["branch"] != data.get("branch", "").upper():
        logger.warning(f"Branch mismatch for USN {data.get('usn')}: expected {parsed['branch']} got {data.get('branch')}")
        return False, None, [f"Branch mismatch: USN indicates {parsed['branch']} but {data['branch']} was provided"]

    if parsed["batch"] != data.get("batch"):
        logger.warning(f"Batch year mismatch for USN {data.get('usn')}: expected {parsed['batch']} got {data.get('batch')}")
        return False, None, [f"Batch year mismatch: USN indicates {parsed['batch']} but {data['batch']} was provided"]

    logger.info(f"Student scrape request validated for USN: {data.get('usn')}")
    return True, {"code": code, "parsed_usn": parsed}, None


def validate_scrape_batch_request(data):
    errors = []

    if not data.get("start_usn"): errors.append("Start USN is required")
    if not data.get("end_usn"): errors.append("End USN is required")
    if not data.get("branch"): errors.append("Branch is required")
    if not data.get("scheme"): errors.append("Scheme year is required")
    if not data.get("semester"): errors.append("Semester is required")
    if not data.get("result_link"): errors.append("Result link is required")

    if errors:
        logger.warning(f"Batch scrape validation failed: {errors}")
        return False, None, errors

    start = parse_usn(data["start_usn"])
    end = parse_usn(data["end_usn"])

    if not start: return False, None, ["Invalid start USN format"]
    if not end: return False, None, ["Invalid end USN format"]


    if start["branch"] != data["branch"]:
        logger.warning(f"Batch year mismatch for USN: expected {start['batch']} got {data.get('batch')}")
        return False, None, [f"Batch year mismatch: USN indicates {start['batch']} but {data['batch']} was provided"]

    if start["batch"] != end["batch"]:
        logger.warning(f"Batch year mismatch between start and end USN: expected {start['batch']} got {end.get('batch')}")
        return False, None, ["Start and end USN batch year mismatch"]

    if int(start["roll_no"]) > int(end["roll_no"]):
        logger.warning(f"Start USN cannot be greater than end USN: got {start['roll_no']}-{end['roll_no']}")
        return False, None, ["Start USN cannot be greater than end USN"]

    if data.get("lateral_start_usn") and data.get("lateral_end_usn"):
        lat_start = parse_usn(data["lateral_start_usn"])
        lat_end = parse_usn(data["lateral_end_usn"])
        if int(lat_start["roll_no"]) > int(lat_end["roll_no"]):
            return False, None, ["Lateral start USN cannot be greater than lateral end USN"]

    code = extract_result_code(data["result_link"])
    if not code:
        logger.warning(f"Invalid VTU results URL: {data.get('result_link')}")
        return False, None, ["Invalid VTU results URL"]

    logger.info(f"Batch scrape request validated: {start['branch']} batch {start['batch']} semester {data['semester']}")
    return True, {
        "code": code,
        "pattern": f"{start['college_code']}{str(start['batch'])[2:]}{start['branch']}",
        "start": int(start["roll_no"]),
        "end": int(end["roll_no"]),
        "branch": start["branch"],
        "batch": start["batch"],
        "lateral_start": int(parse_usn(data["lateral_start_usn"])["roll_no"]) if data.get("lateral_start_usn") else None,
        "lateral_end": int(parse_usn(data["lateral_end_usn"])["roll_no"]) if data.get("lateral_end_usn") else None,
    }, None


def generate_all_usns(pattern, start, end, lateral_start=None, lateral_end=None):
    usns = [f"{pattern}{i:03d}" for i in range(start, end + 1)]
    if lateral_start and lateral_end:
        usns += [f"{pattern}{i:03d}" for i in range(lateral_start, lateral_end + 1)]
    logger.info(f"Generated {len(usns)} USNs for pattern: {pattern}")
    return usns