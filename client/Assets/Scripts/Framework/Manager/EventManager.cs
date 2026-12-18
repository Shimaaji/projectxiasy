using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

/// <summary>
/// 用于里式替换原则 装载 子类的父类
/// </summary>
public abstract class EventInfoBase { }

/// <summary>
/// 用来包裹 对应观察者 函数委托的 类
/// 有参
/// </summary>
/// <typeparam name="T"></typeparam>
public class EventInfo<T> : EventInfoBase
{
    //真正观察者 对应的 函数信息 记录在其中
    public UnityAction<T> actions;

    public EventInfo(UnityAction<T> action)
    {
        actions += action;
    }
}

/// <summary>
/// 用来包裹 对应观察者 函数委托的 类
/// 无参
/// </summary>
public class EventInfo :EventInfoBase
{
    public UnityAction actions;

    public EventInfo(UnityAction action)
    {
        actions += action;
    }
}

public class EventManager : Singleton<EventManager>
{
    private Dictionary<string, EventInfoBase> eventDic = new();

    #region 有参
    public void RegisterEvent<T>(string eventName, UnityAction<T> func)
    {
        if (eventDic.ContainsKey(eventName))
            (eventDic[eventName] as EventInfo<T>).actions += func;
        else
            eventDic.Add(eventName, new EventInfo<T>(func));
    }

    public void UnRegisterEvent<T>(string eventName, UnityAction<T> func)
    {
        if (eventDic.ContainsKey(eventName))
            (eventDic[eventName] as EventInfo<T>).actions -= func;
    }

    public void OnEvent<T>(string eventName, T info)
    {
        if (eventDic.ContainsKey(eventName))
            (eventDic[eventName] as EventInfo<T>).actions?.Invoke(info);
    }
    #endregion

    #region 无参
    public void RegisterEvent(string eventName, UnityAction func)
    {
        if (eventDic.ContainsKey(eventName))
            (eventDic[eventName] as EventInfo).actions += func;
        else
            eventDic.Add(eventName, new EventInfo(func));
    }

    public void UnRegisterEvent(string eventName, UnityAction func)
    {
        if (eventDic.ContainsKey(eventName))
            (eventDic[eventName] as EventInfo).actions -= func;
    }

    public void OnEvent(string eventName)
    {
        if (eventDic.ContainsKey(eventName))
            (eventDic[eventName] as EventInfo).actions?.Invoke();
    }
    #endregion
    public void RemoveAllEvents()
    {
        eventDic.Clear();
    }

    public void RemoveTargetEvents(string eventName)
    {
        if (eventDic.ContainsKey(eventName))
            eventDic.Remove(eventName);
    }
}
