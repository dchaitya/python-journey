from security import verify_password

h= "$argon2id$v=19$m=65536,t=3,p=4$6roKPQcwFb/Y7adCebId2w$GOv1p8hJfIjraOR7mVW6kDj2GhoOnlwE0u7YFG/iOhY"

print(verify_password("stringc1", h) )  # expect True
print(verify_password("wrong-password", h) )      # expect False
print(verify_password("anything", None))    