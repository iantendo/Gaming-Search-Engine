import json  
import pandas as pd

#set debug to 1 to get some testline prints
#2 test the pandas
Debug = 1

#can change test file here.
theFile = "indexes/SampleofData25000.json"

def PageRank(adj_matx, c = .9, tolerance = 1e-6, maxIterations = 20):
    lenmtrx = len(adj_matx)
    if Debug == 1: print(f"length of adjacency matrix : {lenmtrx}")

    #summation of adjacency matrix across the colummns for each row
    degreeMatrix = adj_matx.sum(axis = 1) 

    if Debug == 1: print(f"degree matrix : {degreeMatrix}")

    #divide the original matrix with the degree matrix
    #also to make sure we are not divide by NAN in adjacency  matrix
    divMatrix = adj_matx.div(degreeMatrix, axis = 0).fillna(1.0/lenmtrx)

    if Debug == 1: print(f"the divided matrix : {divMatrix}")

    #using the dampening factor we create the (1-c)/n and then add to all 
    #this is called the teleport but it is how we get the 0.033 in the assignment

    dampening = (1.0 - c) / lenmtrx

    #we also need a transition matrix so we will transpose it
    #.T in pandas does this to the dataFrame

    TransMatrix = divMatrix.T

    if Debug == 1: print(f"the dampening number : {dampening}")
    if Debug == 1: print(f"transposed matrix : {TransMatrix}")

    ranks = pd.Series(1.0 / lenmtrx, index = adj_matx.index)

    #used wiki to get the dampening factor formula
    #https://en.wikipedia.org/wiki/PageRank
    for _ in range(maxIterations):
        newRanks = dampening + c * TransMatrix.dot(ranks)

        #sum the differences and if less than 0.000001 then we return 
        #else ranks is newRanks
        if (newRanks - ranks).abs().sum() < tolerance:
            return newRanks
        ranks = newRanks
    return ranks


def organizePandasandPrint(incomingFile):

    #open Json and load the json file to work through

    #with open(incomingFile, 'r', encoding='utf-8') as f:
        #jsonData = json.load(f)
    # Fix using 'ignore' (skips the bad bytes)
    
    with open(incomingFile, 'r', encoding='utf-8', errors='ignore') as f:    
        jsonData = json.load(f)

    urls = jsonData["urlList"]
    #place the urls into a data from to finish  as well
    pgs_dataFrame = pd.DataFrame({"urlList": urls})

    #put the adjacency matrix into a working panda
    adj_dataFrame = pd.DataFrame(
        jsonData["adjacencyMatrix"],
        dtype="int8",
    )  

    #place the text that is attached to url in df that will hold finished info
    dataSeries = pd.Series(jsonData["collectedData"])
    dataSeries.index = dataSeries.index.astype(int)
    pgs_dataFrame["text"] = dataSeries

    if Debug == 2: print(f"Our adj_dataFrame : {adj_dataFrame}")
    if Debug == 2: print(f"Our pgs_dataFrame : {pgs_dataFrame}")

    #pass the adjacency matrix through and get our page rank for 
    #each url then add to the finished df
    pgs_dataFrame["pagerank"] = PageRank(adj_dataFrame)

    if Debug == 1: print(f"Our urls with page rank : {pgs_dataFrame}")

    # Export directly to a JSON file
    pgs_dataFrame.to_json("outputpagerank25000.json", orient="records", indent=4)

    return


if __name__ == "__main__":
    organizePandasandPrint(theFile)