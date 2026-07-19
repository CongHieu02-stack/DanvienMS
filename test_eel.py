import eel

eel.init('web')

@eel.expose
def ping_vietnamese(text):
    print("Received:", text)
    return {"status": "ok", "echo": text}

print("Starting eel...")
eel.start('index.html', mode=None, port=8689, block=False)

import gevent
while True:
    gevent.sleep(1)
