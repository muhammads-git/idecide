from flask import Flask


app = Flask()

@app.get('/home')
def home():
   return {'message':"Hello"}







