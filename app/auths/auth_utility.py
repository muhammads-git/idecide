from pwdlib import PasswordHash


class PasswordManger():
   def __init__(self):
      self.password_hash = PasswordHash.recommended()

   def hashPassword(self,plain_password : str):
      return self.password_hash.hash(plain_password)


   def verifyPassword(self,plain_password , hashed_password):
      return self.password_hash.verify(plain_password,hashed_password)