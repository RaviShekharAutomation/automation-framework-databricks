import requests

def api_get(method, url, headers=None,params=None):
    return requests.request(method,url,headers=headers,params=params)

