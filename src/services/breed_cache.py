
import streamlit as st

from src.services.breed_service import BreedService

# one shared instance
@st.cache_resource
def get_breed_service():
    return BreedService()

# Cache breed lists for one hour
@st.cache_data(ttl=3600, show_spinner=False)
def load_breeds(species):
    service = get_breed_service()
    return service.get_breeds(species)


# Cache individual breed information
@st.cache_data(ttl=3600, show_spinner=False)
def load_breed_info(*args, **kwargs):
    service = get_breed_service()
    return service.get_breed_info(*args, **kwargs)


class CachedBreedService:
    def get_breeds(self, species):
        return load_breeds(species)

    def get_breed_info(self, *args, **kwargs):
        return load_breed_info(*args, **kwargs)

@st.cache_resource
def get_cached_breed_service():
    return CachedBreedService()

# Preload both species
def preload_breed_data():
    dogs = load_breeds("dog")
    cats = load_breeds("cat")

    return dogs, cats
