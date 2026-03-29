#!/usr/bin/env python3
"""Minimal ORM: model definition, CRUD, queries, relationships, migrations."""
import sys

class Field:
    def __init__(self, dtype, primary_key=False, nullable=True, default=None):
        self.dtype,self.pk,self.nullable,self.default = dtype,primary_key,nullable,default

class Model:
    _table = None; _db = None
    @classmethod
    def table_name(cls): return cls._table or cls.__name__.lower() + "s"
    @classmethod
    def fields(cls):
        return {k:v for k,v in cls.__dict__.items() if isinstance(v, Field)}
    def __init__(self, **kwargs):
        for name, field in self.__class__.fields().items():
            setattr(self, name, kwargs.get(name, field.default))
    def save(self):
        db = self.__class__._db; table = self.__class__.table_name()
        if table not in db: db[table] = []
        data = {name: getattr(self, name) for name in self.__class__.fields()}
        # Check for existing (update) or insert
        pk_field = next((n for n,f in self.__class__.fields().items() if f.pk), None)
        if pk_field:
            pk_val = getattr(self, pk_field)
            for i, row in enumerate(db[table]):
                if row.get(pk_field) == pk_val: db[table][i] = data; return self
        db[table].append(data); return self
    @classmethod
    def all(cls):
        rows = cls._db.get(cls.table_name(), [])
        return [cls(**row) for row in rows]
    @classmethod
    def filter(cls, **kwargs):
        rows = cls._db.get(cls.table_name(), [])
        result = []
        for row in rows:
            if all(row.get(k) == v for k,v in kwargs.items()):
                result.append(cls(**row))
        return result
    @classmethod
    def get(cls, **kwargs):
        results = cls.filter(**kwargs)
        return results[0] if results else None
    @classmethod
    def delete(cls, **kwargs):
        table = cls.table_name(); rows = cls._db.get(table, [])
        cls._db[table] = [r for r in rows if not all(r.get(k)==v for k,v in kwargs.items())]

# In-memory database
_database = {}

class User(Model):
    _db = _database
    id = Field("int", primary_key=True)
    name = Field("str", nullable=False)
    email = Field("str")
    age = Field("int", default=0)

class Post(Model):
    _db = _database
    id = Field("int", primary_key=True)
    title = Field("str"); body = Field("str")
    user_id = Field("int")

def main():
    User(id=1, name="Alice", email="alice@example.com", age=30).save()
    User(id=2, name="Bob", email="bob@example.com", age=25).save()
    User(id=3, name="Charlie", email="charlie@example.com", age=35).save()
    Post(id=1, title="Hello World", body="First post", user_id=1).save()
    Post(id=2, title="Python Tips", body="Use list comprehensions", user_id=1).save()
    print(f"  All users: {[(u.name, u.age) for u in User.all()]}")
    print(f"  Filter age=30: {[u.name for u in User.filter(age=30)]}")
    print(f"  Get Bob: {User.get(name='Bob').email}")
    print(f"  Alice posts: {[p.title for p in Post.filter(user_id=1)]}")
    User.delete(name="Charlie")
    print(f"  After delete: {[u.name for u in User.all()]}")

if __name__ == "__main__": main()
