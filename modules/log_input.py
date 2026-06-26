def load_log_lines(uploaded_file=None, filepath=None):
    """
    Accepts either a Streamlit uploaded file object
    or a local filepath string for CLI/testing use.
    Returns a list of raw log lines.
    """
    if uploaded_file is not None:
        content = uploaded_file.read().decode("utf-8", errors="ignore")
        return content.splitlines(keepends=True)

    if filepath is not None:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.readlines()

    raise ValueError("Provide either an uploaded_file or a filepath.")