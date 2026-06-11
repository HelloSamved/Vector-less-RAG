def read_api_key(file_path):
    api_file = open(file_path, 'r')
    api_key = api_file.read().strip()
    api_file.close()
    return api_key