using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

public abstract class ResInfoBase {
    public int refCount;
}

public class ResInfo<T> : ResInfoBase
{
    public T asset;
    public UnityAction<T> callback;
    public Coroutine coroutine;
    //决定引用计数为0时，是否真正需要移除
    public bool isDelete;

    public void AddRefCount()
    {
        refCount++;
    }

    public void SubRefCount()
    {
        refCount--;
        if (refCount < 0)
        {
            Debug.LogError("引用计数小于0，检查使用和卸载是否配对执行");
        }
    }
}

public class ResourceManager : Singleton<ResourceManager>
{
    private Dictionary<string, ResInfoBase> resDic = new();

    private string FormatResName<T>(string path)
    {
        return path + "_" + typeof(T).Name;
    }

    /// <summary>
    /// 同步加载资源
    /// </summary>
    /// <typeparam name="T"></typeparam>
    /// <param name="path"></param>
    /// <returns></returns>
    public T Load<T>(string path) where T : UnityEngine.Object
    {
        string resName = FormatResName<T>(path);
        ResInfo<T> info;

        //不存在资源
        if (!resDic.ContainsKey(resName))
        {
            //直接加载，加载成功才存入字典中
            T res = Resources.Load<T>(path);
            if (res == null)
            {
                Debug.LogError($"资源加载失败，路径：{path}");
                return null;
            }

            info = new();
            info.asset = res;
            info.AddRefCount();
            resDic.Add(resName, info);
            return res;
        }
        else//存在资源
        {
            //先判断是否加载完成（可能还处在异步加载中）
            info = resDic[resName] as ResInfo<T>;
            info.isDelete = false;
            if (info.asset == null)
            {
                info.AddRefCount();
                //没加载完成，停止其协程并同步加载资源，更新状态后再执行回调
                if (info.coroutine != null)
                {
                    MonoManager.Instance.StopCoroutine(info.coroutine);
                }

                T res = Resources.Load<T>(path);
                UnityAction<T> cb = info.callback;
                info.callback = null;
                info.coroutine = null;

                if (res == null)
                {
                    resDic.Remove(resName);
                    Debug.LogError($"资源加载失败，路径：{path}");
                }
                else
                {
                    info.asset = res;
                }

                cb?.Invoke(res);
                return res;
            }
            else//加载完成，直接返回资源
            {
                return info.asset;
            }
        }
    }

    /// <summary>
    /// 异步加载资源
    /// </summary>
    /// <typeparam name="T"></typeparam>
    /// <param name="path"></param>
    /// <param name="callback"></param>
    public void LoadAsync<T>(string path, UnityAction<T> callback = null) where T : UnityEngine.Object
    {
        string resName = FormatResName<T>(path);
        ResInfo<T> info;
        //如果不存在，则加入字典，填充回调信息，开启协程异步加载
        if (!resDic.ContainsKey(resName))
        {
            info = new();
            info.AddRefCount();
            resDic.Add(resName, info);
            info.callback += callback;
            info.coroutine = MonoManager.Instance.StartCoroutine(ReallyLoadAsync<T>(path));
        }
        else//存在，从字典中取出，并判断是否加载完成
        {
            info = resDic[resName] as ResInfo<T>;
            info.AddRefCount();
            info.isDelete = false;
            //未加载完成，则添加回调函数
            if (info.asset == null)
            {
                info.callback += callback;
            }
            else//已经加载完成，直接执行回调函数
            {
                callback?.Invoke(info.asset);
            }
        }
    }

    private IEnumerator ReallyLoadAsync<T>(string path) where T : UnityEngine.Object
    {
        //异步加载请求
        ResourceRequest rq = Resources.LoadAsync<T>(path);
        yield return rq;

        //加载完成后在字典中记录并更新信息
        string resName = FormatResName<T>(path);
        if (resDic.ContainsKey(resName))
        {
            ResInfo<T> info = resDic[resName] as ResInfo<T>;
            T asset = rq.asset as T;
            info.coroutine = null;

            if (asset == null)
            {
                resDic.Remove(resName);
                Debug.LogError($"资源异步加载失败，路径：{path}");
                UnityAction<T> cb = info.callback;
                info.callback = null;
                if (info.refCount > 0)
                {
                    cb?.Invoke(null);
                }
            }
            else
            {
                info.asset = asset;
                if (info.refCount == 0)
                {
                    info.callback = null;
                    UnLoadAsset<T>(path, info.isDelete, null, false);
                }
                else
                {
                    UnityAction<T> cb = info.callback;
                    info.callback = null;
                    cb?.Invoke(info.asset);
                }
            }
        }
    }

    /// <summary>
    /// 卸载资源
    /// </summary>
    /// <typeparam name="T"></typeparam>
    /// <param name="path"></param>
    public void UnLoadAsset<T>(string path, bool isDelete = false, UnityAction<T> callback = null, bool isSub = true)
    {
        string resName = FormatResName<T>(path);
        //如果字典中记录到了当前资源，有两种情况，一是已加载完成，二是还在加载中
        if (resDic.ContainsKey(resName))
        {
            ResInfo<T> info = resDic[resName] as ResInfo<T>;
            if (isSub)
            {
                info.SubRefCount();
            }
            //记录引用计数为0时，是否马上移除
            info.isDelete = isDelete;
            //资源已加载完成，则直接从字典中移除并卸载
            if (info.asset != null && info.refCount == 0 && info.isDelete)
            {
                resDic.Remove(resName);
                Resources.UnloadAsset(info.asset as UnityEngine.Object);
            }
            else if(info.asset == null)//资源未加载完成，给个标记位，待资源加载完成后再卸载
            {
                if (callback != null)
                {
                    info.callback -= callback;
                }
            }
        }
    }

    /// <summary>
    /// 异步卸载所有未使用的资源
    /// </summary>
    /// <param name="callback"></param>
    public void UnLoadUnusedAssets(UnityAction callback = null)
    {
        MonoManager.Instance.StartCoroutine(ReallyUnLoadUnusedAssets(callback));
    }

    private IEnumerator ReallyUnLoadUnusedAssets(UnityAction callback = null)
    {
        //真正移除不使用的资源之前，把手动记录的那些引用计数为0，且没有被移除记录的资源  移除掉
        List<string> list = new();
        foreach (string path in resDic.Keys)
        {
            if (resDic[path].refCount == 0)
            {
                list.Add(path);
            }
        }
        foreach (string path in list)
        {
            resDic.Remove(path);
        }

        AsyncOperation operation = Resources.UnloadUnusedAssets();
        yield return operation;
        callback?.Invoke();
    }

    /// <summary>
    /// 获取当前某个资源的引用计数
    /// </summary>
    /// <typeparam name="T"></typeparam>
    /// <param name="path"></param>
    /// <returns></returns>
    public int GetRefCount<T>(string path)
    {
        string resName = FormatResName<T>(path);
        if (resDic.ContainsKey(resName))
        {
            return (resDic[resName] as ResInfo<T>).refCount;
        }
        return 0;
    }

    /// <summary>
    /// 清空字典
    /// </summary>
    /// <param name="callback"></param>
    public void ClearDic(UnityAction callback)
    {
        MonoManager.Instance.StartCoroutine(ReallyClearDic(callback));
    }

    private IEnumerator ReallyClearDic(UnityAction callback)
    {
        resDic.Clear();
        AsyncOperation operation = Resources.UnloadUnusedAssets();
        yield return operation;
        callback?.Invoke();
    }
}
