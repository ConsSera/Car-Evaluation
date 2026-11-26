import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
LABELS = ['unacc', 'acc', 'good', 'vgood']
COLUMNS = ['buying','maint','doors','persons','lug_boot','safety','actual']

def baseline(buying, maint, doors, persons, boot, safety):
    """Ordered rules: first matching rule wins."""
    if safety == 'low' or persons == '2':
        return 'unacc'
    if buying == 'vhigh' or maint == 'vhigh':
        return 'unacc'
    if safety == 'high' and buying == 'low' and maint == 'low' and boot == 'big':
        return 'vgood'
    if safety == 'high' and buying in ('low','med') and maint in ('low','med'):
        return 'good'
    return 'acc'

def hierarchical(buying, maint, doors, persons, boot, safety):
    """Explicit intermediate facts followed by ordered decision rules."""
    if safety == 'low' or persons == '2':
        return 'unacc'
    if (buying == 'vhigh' and maint in ('vhigh','high')) or (buying == 'high' and maint == 'vhigh'):
        price = 'poor'
    elif buying in ('low','med') and maint in ('low','med'):
        price = 'favourable'
    else:
        price = 'moderate'
    if (doors == '2' and persons == 'more') or (doors == '2' and boot == 'small'):
        comfort = 'poor'
    elif boot == 'big' or (boot == 'med' and doors in ('4','5more')):
        comfort = 'strong'
    else:
        comfort = 'adequate'
    if price == 'poor' or comfort == 'poor':
        return 'unacc'
    if safety == 'med' and (price == 'moderate' or comfort == 'adequate'):
        return 'unacc'
    if safety == 'high' and price == 'favourable' and comfort == 'strong':
        return 'vgood'
    if price == 'favourable' and (safety == 'high' or comfort == 'strong'):
        return 'good'
    return 'acc'

def metrics(actual, predicted):
    matrix = [[sum(a == x and p == y for a,p in zip(actual,predicted)) for y in LABELS] for x in LABELS]
    details = []
    for i,label in enumerate(LABELS):
        tp = matrix[i][i]
        precision = tp / sum(row[i] for row in matrix) if sum(row[i] for row in matrix) else 0
        recall = tp / sum(matrix[i])
        f1 = 2*precision*recall/(precision+recall) if precision+recall else 0
        details.append((label,precision,recall,f1))
    return matrix, details, sum(matrix[i][i] for i in range(4))/len(actual), sum(x[3] for x in details)/4

def main():
    with (ROOT/'car.data').open() as f:
        rows = list(csv.reader(f))
    domains = [set(x) for x in [('vhigh','high','med','low'),('vhigh','high','med','low'),('2','3','4','5more'),('2','4','more'),('small','med','big'),('low','med','high'),LABELS]]
    assert len(rows)==1728 and len({tuple(r[:6]) for r in rows})==1728
    assert all(len(r)==7 and all(v in d for v,d in zip(r,domains)) for r in rows)
    actual = [r[-1] for r in rows]
    predictions = [[fn(*r[:6]) for r in rows] for fn in (baseline,hierarchical)]
    print('Class counts:', Counter(actual))
    for name,pred in zip(('Baseline','Hierarchical'),predictions):
        matrix, details, accuracy, macro = metrics(actual,pred)
        print(name, 'accuracy',accuracy,'macro F1',macro,'balanced accuracy',sum(x[2] for x in details)/4)
        print('Confusion matrix:',matrix)
        print('Class, precision, recall, F1:',details)
        print('False acceptance:',sum(a=='unacc' and p!='unacc' for a,p in zip(actual,pred)))
        print('False rejection:',sum(a!='unacc' and p=='unacc' for a,p in zip(actual,pred)))
    with (ROOT/'predictions.csv').open('w',newline='') as f:
        writer = csv.writer(f); writer.writerow(COLUMNS+['baseline','hierarchical'])
        writer.writerows([r+[p,q] for r,p,q in zip(rows,*predictions)])
    print('Baseline only correct:',sum(a==p and a!=q for a,p,q in zip(actual,*predictions)))
    print('Hierarchical only correct:',sum(a!=p and a==q for a,p,q in zip(actual,*predictions)))

if __name__ == '__main__':
    main()
