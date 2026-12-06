from flask import Flask, render_template, url_for, request
#render_template looks at a 'templates' directory and grabs that html
import whoosh
import json
import math
from whoosh.index import create_in
from whoosh.index import open_dir
from whoosh.fields import Schema, TEXT, ID, KEYWORD, NUMERIC
from whoosh.fields import * #is supposed to be the same as above but was giving hass
from whoosh.qparser import QueryParser
from whoosh.qparser import MultifieldParser
from whoosh import qparser, sorting
from whoosh import scoring, query  #this is the similar links based on query
from whoosh.scoring import WeightingModel  #this is the similar links based on query

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    print('Hiya') #testline
    return render_template('index.html')

@app.route('/multichoice/', methods = ['GET', 'POST'])
def multichoice():
    print('jump to multichoice')
    framework_options = ['shooter', 'casual', 'rpg', 'simulation', 'racing',
        'sports', 'metroidvania', 'shmup', 'fighting', 'arcade', 'rhythm',
        'horror', 'strategy', 'space', 'sci-fi', 'tower', 'rogue-like', 'adventure',
        'platformer', 'mmo', 'puzzle', 'openworld']

    return render_template('multi.html', options = framework_options)


@app.route('/multiresult/', methods = ['GET', 'POST']) 
def multiresult():
    global mysearch
    selected_frameworks = [] #list that we will drop selected into

    if request.method == 'POST':
        data = request.form
    else:
        data = request.args

    selected_frameworks = data.getlist('frameworks')

    url, score, title = mysearch.multisearch(selected_frameworks)

    return render_template('multiresult.html', query = selected_frameworks, results=zip(title, url, score))


@app.route('/results/', methods = ['GET', 'POST'])
def results():
    global mysearch
    if request.method == 'POST':
        data = request.form
    else:
        data = request.args

    keywordquery = data.get('searchterm')
    #test = data.get('test')

    print('Keyword Query is: ' + keywordquery)
    #print('Test Query is: ' + test)

    url, score, title = mysearch.search(keywordquery)

    #sim = mysearch.searchsimcosine(keywordquery)

    return render_template('results.html', query=keywordquery, results=zip(title, url, score))


def euclidNorm (termFrequency, searcher, fieldinSchema):
    return
     
     

class theWhooshSearch(object):

    """docstring for theMyWhooshSearch"""
    def __init__(self):
        super(theWhooshSearch, self).__init__()

    #This search is built around AND/conjuctive. Every word in string
        #must be in the search in order to show.
        #have this currently only m

    #TODO This is currently not working. May have to do this another way.
    def searchsimcosine(self, queryEntered):


            return topTensimurls
            
    #will measure the listed terms in TF-IDF with whoosh
    def multisearch(self, listEntered):
        with self.indexer.searcher(weighting = scoring.TF_IDF()) as searcher:
            
            #query.Term Matches documents containing the given term (fieldname+text pair).
            term_queries = [query.Term("description", term) for term in listEntered]

            #need to do this in an OR maner / Matches documents that match ANY of the subqueries.
            combinedQuery = query.Or(term_queries)

            result = searcher.search(combinedQuery, limit = 10)

            topTen = [hit['id'] for hit in result]
            topDescription = [fit['description'] for fit in result]
            topScore = [hit.score for hit in result]

            titleList = [string.split(" - ")[0] for string in topDescription]

            #TESTLINES uncomment to debug
            #print(f"The top Ten urls : {topTen}")
            #print(f"The top Ten url titles: {titleList}")

            return(topTen, topScore, titleList)

    #The page ranking was pre prepped. THis goes in and finds 
        #the matching query and spits out the highest top 10 ranking.
    def search(self, queryEntered):

        with self.indexer.searcher() as searcher:
            parser = QueryParser("description", schema = self.indexer.schema)
            query = parser.parse(queryEntered)

            #reminder, our page rank is pre ranked on a json
            #creates a facet pointing to the pagerank field
            pagerank_facet = sorting.FieldFacet("pagerank", reverse = True)

            #using the facet we now screen only top ten results
            results = searcher.search(query, limit = 10, sortedby = pagerank_facet)

            topTen = [hit['id'] for hit in results]
            topScore = [bit['pagerank'] for bit in results]
            topDescription = [fit['description'] for fit in results]

            #Grab the first part of the description and make it the title 
            titleList = [string.split(" - ")[0] for string in topDescription]

            #TESTLINES uncomment to debug
            #print(f"The top Ten urls : {topTen}")
            #print(f"The top Ten scores: {topScore}")
            #print(f"The top Ten url titles: {titleList}")

            return topTen, topScore, titleList

    def index(self):
        #create schema which is backend for whoosh
        #id stores the URL 
        schema = Schema(
            id = ID(stored = True),
            description = TEXT(stored = True, vector = True),
                #vector true needed to allows us to calculate Euclideon norm
            pagerank = NUMERIC(float, stored = True)
        )

        indexer = create_in('indexes', schema)
        writer = indexer.writer()

        #open the json file that holds page rank
        with open('indexes/outputpagerank500.json', 'r', encoding='utf-8') as f:
            jsonDataRating = json.load(f)

        for doc in jsonDataRating:
			#if any missing values, Tere shouldn't be 
            raw_pagerank = doc.get('pagerank', 0.0)

            writer.add_document(
                id = str(doc.get('urlList')),
                description = doc.get('text'),
                pagerank=float(raw_pagerank)  # Enforces floating-point format
            )
        writer.commit()
        self.indexer = indexer
		

if __name__ == '__main__':
	global mysearch
	mysearch = theWhooshSearch() #sends to class and inits
	mysearch.index()
	app.run(debug=True)