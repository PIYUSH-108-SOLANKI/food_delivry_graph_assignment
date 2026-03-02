import uvicorn
import graphene
from fastapi import FastAPI
from starlette_graphene import GraphQLApp

from database import connect_db
from queries.root import Query
from mutations.mutations import Mutation

# Step 1: Connect to MongoDB
connect_db()

# Step 2: Build the GraphQL Schema
schema = graphene.Schema(query=Query, mutation=Mutation)

# Step 3: Create FastAPI app and mount GraphQL at /graphql
# graphiql=True → opens GraphiQL UI when you visit /graphql in browser
app = FastAPI()
app.mount("/graphql", GraphQLApp(schema=schema, graphiql=True))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
