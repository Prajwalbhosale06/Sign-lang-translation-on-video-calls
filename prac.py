from sklearn.linear_model import LogisticRegression


x=[[90],[30],[60]]
y=["pass","fail","pass"]

lg=LogisticRegression()

lg.fit(x,y)
res=lg.predict([[90]])
print(res)