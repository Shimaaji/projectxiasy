using Mono.Cecil;
using System.Collections.Generic;
using System.Xml.Linq;
using UnityEngine;

/// <summary>
/// 池子对象
/// </summary>
public class PoolData
{
    //存储的对象（记录的是没有使用的）
    private Stack<GameObject> dataStack = new();
    //记录使用中的对象
    private List<GameObject> usingList = new();
    //根节点
    private GameObject rootObj;
    //对象池上限
    private int maxNum;
    public bool NeedCreateObj => usingList.Count < maxNum;
    public int Count => dataStack.Count;
    public int UsingCount => usingList.Count;

    public PoolData(GameObject root, string name, GameObject usingObj)
    {
        if (PoolManager.isOpenLayout)
        {
            rootObj = new(name + "Root");
            rootObj.transform.SetParent(root.transform);
        }
        //创建池数据时，外部肯定是会创建一个对象的
        //要把创建的对象放入正在使用的列表中
        PushUsingList(usingObj);

        PoolObj obj = usingObj.GetComponent<PoolObj>();
        maxNum = obj.maxCount;
    }

    public GameObject Pop()
    {
        GameObject go;
        if (Count > 0)
        {
            go = dataStack.Pop();
        }
        else
        {
            go = usingList[0];
            usingList.RemoveAt(0);
        }
        usingList.Add(go);
        go.SetActive(true);
        if (PoolManager.isOpenLayout)
            go.transform.SetParent(null);
        return go;
    }

    public void Push(GameObject go)
    {
        go.SetActive(false);
        if (PoolManager.isOpenLayout)
            go.transform.SetParent(rootObj.transform);
        dataStack.Push(go);
        //对象已不再使用
        usingList.Remove(go);
    }

    /// <summary>
    /// 将对象压入正在使用中的容器
    /// </summary>
    /// <param name="go"></param>
    public void PushUsingList(GameObject go)
    {
        usingList.Add(go);
    }
}

public class PoolManager : Singleton<PoolManager>
{
    private Dictionary<string, PoolData> poolDic = new();
    private GameObject rootObj;
    public static bool isOpenLayout = true;

    /// <summary>
    /// 取对象
    /// </summary>
    /// <param name="name"></param>
    /// <returns></returns>
    public GameObject GetObj(string name)
    {
        GameObject go;
        if (!poolDic.ContainsKey(name) ||
            (poolDic[name].Count == 0 && poolDic[name].NeedCreateObj))
        {
            //没有对象时，则首次创建
            go = GameObject.Instantiate(Resources.Load<GameObject>(name));
            go.name = name;

            if (!poolDic.ContainsKey(name))
            {
                //创建好后加入 正在使用中的对象 列表
                if (rootObj == null && isOpenLayout)
                    rootObj = new("Pool");
                poolDic.Add(name, new(rootObj, name, go));
            }
            else
            {
                poolDic[name].PushUsingList(go);
            }
        }
        else
        {
            //有对象，但超上限了
            go = poolDic[name].Pop();
        }
        return go;
    }

    public void PushObj(GameObject go)
    {
        poolDic[go.name].Push(go);
    }

    public void ClearPool()
    {
        poolDic.Clear();
        rootObj = null;
    }
}
