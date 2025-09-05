from fetcher.ahrefs import AhrefsFetcher
from fetcher.DataForSeo import DataForSeo

class AhrefsPlusDataForSeo(AhrefsFetcher, DataForSeo):
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        
        AhrefsFetcher.__init__(self, **kwargs)
        DataForSeo.__init__(self, **kwargs)
        self.error_links = []

    def fetch(self):
        self.error_links = AhrefsFetcher.fetch(self)


    def make_analyzer(self, _domains, calculate_data_for_seo=True):
        super(AhrefsPlusDataForSeo, self).analyzer(self.error_links, _domains, calculate_data_for_seo=calculate_data_for_seo)

    def save_to_file(self, *args, **kwargs):
        pass

    